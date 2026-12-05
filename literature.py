"""Retrieve literature once and screen the shared records through each lens."""

import hashlib
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from html import unescape
from threading import Lock
from urllib.parse import quote
from xml.etree import ElementTree as ET

import requests

from domain_config import LEGACY_BOTH, LENS_TERMS, SOURCES, VALIDATION_STATUS
from evidence_utils import classify_support_level, rank_record
from logger import get_logger
from models import SnapshotModel

log = get_logger(__name__)

NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
EUROPE_PMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
OPENALEX = "https://api.openalex.org/works"
CROSSREF = "https://api.crossref.org/works"
HTTP_RETRY_STATUS = {429, 500, 502, 503, 504}
SOURCE_BUDGET = 18.0
_pubmed_lock = Lock()
_next_pubmed_request = 0.0


class SourceUnavailable(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _clean(text: str | None) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]{1,200}>", "", text or ""))).strip()


def _year(value) -> int | None:
    match = re.search(r"\b(?:18|19|20)\d{2}\b", str(value))
    return int(match.group()) if match else None


def _doi(value: str | None) -> str:
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "",
                  (value or "").strip().lower())


def _record(title, abstract="", url="", year=None, doi="", pmid="", publication_type=""):
    doi = _doi(doi)
    return {
        "title": _clean(title),
        "abstract": _clean(abstract),
        "year": _year(year),
        "doi": doi,
        "pmid": str(pmid or ""),
        "url": url or (f"https://doi.org/{quote(doi, safe='/')}" if doi else ""),
        "publication_type": _clean(publication_type),
    }


def _pace_pubmed(deadline: float) -> None:
    global _next_pubmed_request
    with _pubmed_lock:
        now = time.monotonic()
        slot = max(now, _next_pubmed_request)
        if slot + 0.5 >= deadline:
            raise SourceUnavailable("timeout", "PubMed request window expired. Try again.")
        interval = 0.11 if os.getenv("NCBI_API_KEY") else 0.36
        _next_pubmed_request = slot + interval
    if slot > now:
        time.sleep(slot - now)


def _retry_after(value: str | None, fallback: float) -> float:
    if value:
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                return max(0.0, parsedate_to_datetime(value).timestamp() - time.time())
            except (TypeError, ValueError, OverflowError):
                return fallback
    return fallback


def _get(session, url, params, deadline, *, pubmed=False):
    for attempt in range(2):
        if pubmed:
            _pace_pubmed(deadline)
        remaining = deadline - time.monotonic()
        if remaining <= 0.5:
            raise SourceUnavailable("timeout", "Source timed out. Try again.")
        pause = 0.4
        try:
            response = session.get(
                url, params=params,
                timeout=(min(2.5, remaining / 3), min(4.5, remaining * 2 / 3)),
            )
        except (requests.Timeout, requests.ConnectionError):
            last_error = SourceUnavailable("connection", "Could not reach this source. Try again.")
        else:
            status = response.status_code
            if status < 400:
                return response
            if status == 429:
                last_error = SourceUnavailable("rate_limited", "Source rate limit reached. Retry later.")
            elif status in (401, 403):
                raise SourceUnavailable("access_denied", "Source denied access. Check service credentials or use another source.")
            elif status in HTTP_RETRY_STATUS:
                last_error = SourceUnavailable("upstream_error", f"Source returned HTTP {status}. Try again.")
            else:
                raise SourceUnavailable("request_rejected", f"Source rejected this query (HTTP {status}).")
            pause = _retry_after(response.headers.get("Retry-After"), pause)
        if attempt or not pause + 0.5 < deadline - time.monotonic():
            raise last_error
        time.sleep(pause)


def _fetch_pubmed(session, query, limit, deadline):
    identity = {"tool": "EcoSentia"}
    if email := os.getenv("ECOSENTIA_EMAIL"):
        identity["email"] = email
    if key := os.getenv("NCBI_API_KEY"):
        identity["api_key"] = key
    result = _get(
        session, f"{NCBI}/esearch.fcgi",
        {**identity, "db": "pubmed", "term": query, "retmode": "json",
         "retmax": limit, "sort": "relevance"},
        deadline, pubmed=True,
    ).json()
    ids = result["esearchresult"]["idlist"]
    if not ids:
        return []
    response = _get(
        session, f"{NCBI}/efetch.fcgi",
        {**identity, "db": "pubmed", "id": ",".join(ids), "retmode": "xml"},
        deadline, pubmed=True,
    )
    root = ET.fromstring(response.content)
    if root.tag != "PubmedArticleSet" or root.find(".//ERROR") is not None:
        raise ValueError("Unexpected PubMed response.")
    articles = []
    for item in root.findall(".//PubmedArticle"):
        pmid = item.findtext("./MedlineCitation/PMID", "")
        title = item.find("./MedlineCitation/Article/ArticleTitle")
        abstract = " ".join(
            " ".join(filter(None, (part.get("Label"), "".join(part.itertext()))))
            for part in item.findall("./MedlineCitation/Article/Abstract/AbstractText")
        )
        articles.append(_record(
            "".join(title.itertext()) if title is not None else "", abstract,
            f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
            item.findtext(".//PubDate/Year") or item.findtext(".//PubDate/MedlineDate"),
            item.findtext('.//ArticleId[@IdType="doi"]'), pmid,
            ", ".join(part.text for part in item.findall(".//PublicationType") if part.text),
        ))
    if not articles:
        raise ValueError("PubMed returned no article metadata for the matching IDs.")
    return articles


def _fetch_europe_pmc(session, query, limit, deadline):
    data = _get(session, EUROPE_PMC, {
        "query": query, "pageSize": limit, "resultType": "core", "format": "json",
    }, deadline).json()
    return [
        _record(
            item.get("title"), item.get("abstractText"),
            f"https://europepmc.org/article/{item['source']}/{item['id']}",
            item.get("pubYear"), item.get("doi"),
            item.get("pmid") or (item["id"] if item["source"] == "MED" else ""),
            ", ".join((item.get("pubTypeList") or {}).get("pubType") or []),
        )
        for item in data["resultList"]["result"]
    ]


def _fetch_openalex(session, query, limit, deadline):
    params = {"search": query, "per_page": limit}
    if key := os.getenv("OPENALEX_API_KEY"):
        params["api_key"] = key
    results = _get(session, OPENALEX, params, deadline).json()["results"]
    records = []
    for item in results:
        index = item.get("abstract_inverted_index") or {}
        words = sorted(
            (position, word) for word, positions in index.items() for position in positions
        )
        pmid = (item.get("ids") or {}).get("pmid") or ""
        records.append(_record(
            item.get("title"), " ".join(word for _, word in words),
            item.get("id"), item.get("publication_year"), item.get("doi"),
            pmid.rstrip("/").rsplit("/", 1)[-1], item.get("type"),
        ))
    return records


def _fetch_crossref(session, query, limit, deadline):
    params = {"query.bibliographic": query, "rows": limit}
    if email := os.getenv("ECOSENTIA_EMAIL"):
        params["mailto"] = email
    results = _get(session, CROSSREF, params, deadline).json()["message"]["items"]
    return [
        _record(
            (item.get("title") or [""])[0], item.get("abstract"), item.get("URL"),
            (item.get("published") or {}).get("date-parts"),
            item.get("DOI"), publication_type=item.get("type"),
        )
        for item in results
    ]


def _provider_query(source: str, query: str) -> str:
    if source != "Crossref":
        return query
    positive = re.split(r"\s+NOT\s+", query, maxsplit=1)[0]
    # Crossref uses ranked bibliographic keywords. Use one phrase per OR group.
    preferred = [re.split(r"\s+OR\s+", group, maxsplit=1)[0] for group in re.split(r"\s+AND\s+", positive)]
    return " ".join(re.sub(r'[()"*]', '', term).strip() for term in preferred).strip() or positive


def _fetch_source(source, query, limit):
    fetchers = {
        "PubMed": _fetch_pubmed, "Europe PMC": _fetch_europe_pmc,
        "OpenAlex": _fetch_openalex, "Crossref": _fetch_crossref,
    }
    query = _provider_query(source, query)
    try:
        with requests.Session() as session:
            session.headers["User-Agent"] = "EcoSentia/0.6 (literature screening)"
            records = fetchers[source](session, query, limit, time.monotonic() + SOURCE_BUDGET)
        records = [record for record in records if record["title"]]
        for record in records:
            record["source"] = source.lower()
            record["sources"] = [source]
        return records, {
            "status": "ok" if records else "no_results", "count": len(records), "query": query,
        }
    except SourceUnavailable as exc:
        code, detail = exc.code, str(exc)
    except (ValueError, KeyError, TypeError, ET.ParseError):
        code, detail = "invalid_response", "Source response could not be read. Try again or choose another source."
    except requests.RequestException:
        code, detail = "connection", "Could not reach this source. Try again."
    log.warning("Literature source %s unavailable (%s)", source, code)
    return [], {"status": "unavailable", "count": 0, "query": query, "code": code, "detail": detail}


def _deduplicate(records):
    unique = []
    for record in records:
        title_key = re.sub(r"\W+", "", record["title"].casefold())
        match = next((
            item for item in unique
            if (record["doi"] and record["doi"] == item["doi"])
            or (record["pmid"] and record["pmid"] == item["pmid"])
            or (
                title_key == re.sub(r"\W+", "", item["title"].casefold())
                and (not item["doi"] or not record["doi"])
                and (item["year"] == record["year"] or None in (item["year"], record["year"]))
            )
        ), None)
        if match is None:
            unique.append(record.copy())
            continue
        match["sources"] = list(dict.fromkeys(match["sources"] + record["sources"]))
        for key in ("doi", "pmid", "url", "year", "publication_type"):
            match[key] = match[key] or record[key]
        if len(record["abstract"]) > len(match["abstract"]):
            match["abstract"] = record["abstract"]

    for item in unique:
        fallback = hashlib.sha256(f"{item['title']}:{item['year']}".encode()).hexdigest()[:16]
        item["id"] = item["doi"] or (f"pmid:{item['pmid']}" if item["pmid"] else fallback)
        item["excerpt"] = item["abstract"][:500]
        item["validation_status"] = VALIDATION_STATUS
    return unique


def retrieve(query: str, sources: list[str], max_results: int) -> tuple[list[dict], dict]:
    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        futures = {source: pool.submit(_fetch_source, source, query, max_results) for source in sources}
        results = {source: future.result() for source, future in futures.items()}
    return _deduplicate([record for records, _ in results.values() for record in records]), {
        source: status for source, (_, status) in results.items()
    }


def build_snapshot(records: list[dict], sources: dict, claim: str, lens: str, limit: int) -> SnapshotModel:
    ranked = [rank_record(record, claim, LENS_TERMS.get(lens, [])) for record in records]
    ranked.sort(key=lambda record: (-record["score"], record["title"].casefold()))
    unavailable = sum(result["status"] == "unavailable" for result in sources.values())
    if unavailable and unavailable == len(sources):
        status, summary = "unavailable", "The selected sources could not be reached or read. Retry the scan."
    elif unavailable:
        status, summary = "partial", "Some sources were unavailable. Review the coverage before interpreting this scan."
    elif not ranked:
        status, summary = "no_results", "The selected sources returned no records. Try a broader query or other sources."
    else:
        status, summary = "complete", "Screen the retrieved titles and abstracts for relevance to the specific claim."
    snapshot = SnapshotModel(
        combined_count=len(ranked),
        direct_hits=sum(record["is_direct_hit"] for record in ranked),
        summary=summary, top_titles=[record["title"] for record in ranked[:limit]],
        top_records=ranked[:limit], retrieval_status=status, source_results=sources,
    )
    snapshot.support_level = classify_support_level(snapshot)
    return snapshot


def run_evidence_scan(
    query: str,
    source: str,
    max_results: int,
    claim_text: str,
    preset: str = "fog",
    lens: str = "mechanism",
    exclude_terms: str = "",
) -> dict:
    by_name = {item.casefold(): [item] for item in SOURCES}
    by_name.update(both=list(LEGACY_BOTH), all=list(SOURCES))
    selected = by_name[(source or "Both").casefold()]
    records, statuses = retrieve(query, selected, max_results)
    return build_snapshot(records, statuses, claim_text, lens, max_results).model_dump()
