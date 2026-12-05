from unittest.mock import Mock, patch

import pytest
import requests
from fastapi.testclient import TestClient

import api
import literature
from domain_config import ALL_LENSES
from evidence_utils import rank_record
from query_builder import build_refined_query

CLIENT = TestClient(api.app)
URL = "/evidence/scan-all-lenses"
CLAIM = "Lotus leaf surface texture allows water droplets to remove particles."
PAYLOAD = {"claim": CLAIM, "preset": "custom", "sources": ["PubMed", "Crossref"]}


def sample(source, doi="10.1000/lotus", abstract=""):
    return {
        **literature._record(
            "Lotus leaf surface texture", abstract, "https://doi.org/10.1000/lotus",
            2020, doi, publication_type="journal article",
        ),
        "source": source.lower(), "sources": [source],
    }


def test_one_pool_deduplicates_and_traces_claim_to_lens(monkeypatch):
    fetched = []

    def fixture(source, query, limit):
        fetched.append(source)
        abstract = "Water droplets remove particles. We tested the causal mechanism with controls." if source == "PubMed" else ""
        return [sample(source, abstract=abstract)], {"status": "ok", "count": 1, "query": query}

    monkeypatch.setattr(literature, "_fetch_source", fixture)
    result = CLIENT.post(URL, json=PAYLOAD)
    assert result.status_code == 200
    audit = result.json()
    assert sorted(fetched) == ["Crossref", "PubMed"]
    assert list(audit["lens_matrix"]) == ALL_LENSES
    snapshot = audit["snapshot"]
    assert snapshot["retrieval_status"] == "complete"
    assert snapshot["combined_count"] == 1
    record = snapshot["top_records"][0]
    assert record["sources"] == ["PubMed", "Crossref"]
    assert "causal mechanism" in record["abstract"]
    mechanism = audit["lens_matrix"]["mechanism"]
    assert mechanism["evidence_ids"] == [record["id"]]
    assert "causal" in mechanism["evidence_matches"][record["id"]]
    assert mechanism["validation_status"] == "Not assessed by EcoSentia"
    assert audit["lens_matrix"]["safety"]["expert_review_required"]


@pytest.mark.parametrize(
    ("statuses", "expected", "ok"),
    [
        (["unavailable", "ok"], "partial", True),
        (["unavailable", "no_results"], "partial", True),
        (["unavailable", "unavailable"], "unavailable", False),
        (["no_results", "no_results"], "no_results", True),
    ],
)
def test_source_failure_is_distinct_from_no_matches(monkeypatch, statuses, expected, ok):
    def fixture(source, query, limit):
        status = statuses[PAYLOAD["sources"].index(source)]
        records = [sample(source)] if status == "ok" else []
        return records, {"status": status, "count": len(records), "query": query}

    monkeypatch.setattr(literature, "_fetch_source", fixture)
    audit = CLIENT.post(URL, json={**PAYLOAD, "lenses": ["safety"]}).json()
    assert audit["snapshot"]["retrieval_status"] == expected
    assert audit["ok"] is ok
    assert list(audit["lens_matrix"]) == ["safety"]
    assert bool(audit["lens_matrix"]["safety"]["error"]) is (expected == "unavailable")


def test_fifteen_consecutive_scans_recover_from_one_provider_outage(monkeypatch):
    runs = 0

    def fake(source, query, limit):
        nonlocal runs
        if source == "PubMed":
            runs += 1
        status = "unavailable" if source == "PubMed" and runs == 8 else "ok"
        return ([sample(source)] if status == "ok" else []), {"status": status, "query": query}

    monkeypatch.setattr(literature, "_fetch_source", fake)
    for index in range(1, 16):
        response = CLIENT.post(URL, json={
            **PAYLOAD, "claim": f"{CLAIM} Variant {index}.", "lenses": [ALL_LENSES[(index - 1) % len(ALL_LENSES)]],
        })
        assert response.status_code == 200
        assert response.json()["snapshot"]["retrieval_status"] == ("partial" if index == 8 else "complete")
        assert response.json()["snapshot"]["combined_count"] == 1
    assert runs == 15


def test_legacy_selection_and_prompt_endpoints(monkeypatch):
    monkeypatch.setattr(api, "retrieve", lambda query, sources, limit: (
        [sample("PubMed")], {source: {"status": "ok", "query": query} for source in sources},
    ))
    scan = CLIENT.post("/evidence/scan", json={"claim": CLAIM, "source": "both"}).json()
    assert list(scan["snapshot"]["source_results"]) == ["PubMed", "OpenAlex"]
    assert scan["snapshot"]["support_basis"] == "lexical-retrieval"
    prompts = CLIENT.post("/evidence/prompts", json={
        "preset": "custom", "lens": "mechanism", "claim": CLAIM,
        "query_text": scan["query_text"], "snapshot": scan["snapshot"],
    }).json()["prompts"]
    assert "external AI assistant" in prompts["destination"]
    assert "Lotus leaf surface texture" in prompts["master_prompt"]
    assert "Verdict" not in prompts["master_prompt"]


def test_retry_limit_and_retry_after():
    busy = Mock(status_code=429, headers={"Retry-After": "120"})
    recovered = Mock(status_code=200)
    session = Mock()
    session.get.side_effect = [busy, recovered]
    with patch.object(literature.time, "monotonic", return_value=0):
        with pytest.raises(literature.SourceUnavailable) as failure:
            literature._get(session, "https://example.test", {}, 18)
    assert failure.value.code == "rate_limited"
    assert session.get.call_count == 1
    session.reset_mock()
    session.get.side_effect = [requests.Timeout(), recovered]
    with patch.object(literature.time, "monotonic", return_value=0), patch.object(literature.time, "sleep"):
        assert literature._get(session, "https://example.test", {}, 18) is recovered
    assert session.get.call_count == 2


def test_query_prefers_translation_fields_and_preserves_legacy_preset():
    query = build_refined_query(
        "custom", "", CLAIM, "safety",
        biological_model="Lotus leaf, Nelumbo nucifera",
        target_function="self-cleaning",
        exclude_terms="remote sensing",
    )
    assert query == '("Lotus leaf" OR "Nelumbo nucifera") AND "self-cleaning" NOT "remote sensing"'
    assert literature._provider_query("Crossref", query) == "Lotus leaf self-cleaning"
    assert "desert beetle" in build_refined_query("fog", "", CLAIM, "mechanism")
    assert "extracellular vesicle" in build_refined_query("ev", "", CLAIM, "mechanism")


def test_validation_and_no_match_overstatement():
    assert CLIENT.post(URL, json={**PAYLOAD, "claim": "    "}).status_code == 422
    assert CLIENT.post(URL, json={**PAYLOAD, "sources": ["Unknown"]}).status_code == 422
    record = rank_record(sample("PubMed"), "Novel medical device", ["safety"])
    assert record["is_direct_hit"] is False
    assert not record["matched_claim_terms"]
