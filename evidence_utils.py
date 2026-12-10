"""Shared terminology and text matching for literature screening."""

import re

from domain_config import get_support_definition
from models import SnapshotModel
from query_builder import terms


def match_terms(text: str, candidates: list[str]) -> list[str]:
    text = re.sub(r"\s+", " ", text.casefold())
    return [
        term for term in dict.fromkeys(candidates)
        if re.search(rf"(?<!\w){re.escape(term.casefold())}(?!\w)", text)
    ]


def rank_record(record: dict, claim: str, lens_terms: list[str]) -> dict:
    title = record["title"]
    abstract = record["abstract"]
    claim_terms = list(dict.fromkeys(terms(claim)))
    matched_claim = match_terms(f"{title} {abstract}", claim_terms)
    matched_lens = match_terms(f"{title} {abstract}", lens_terms)
    matched_title = match_terms(title, claim_terms)
    close = len(matched_claim) >= min(3, len(claim_terms)) and bool(matched_title)
    if close:
        relevance = "Shared claim terminology"
    elif matched_claim or matched_lens:
        relevance = "Some shared terminology"
    else:
        relevance = "Screen manually"
    score = 2 * len(matched_title) + len(matched_claim) + min(len(matched_lens), 3)
    return {
        **record,
        "score": score / (3 * len(claim_terms) + 3),
        "matched_terms": list(dict.fromkeys(matched_claim + matched_lens)),
        "matched_claim_terms": matched_claim,
        "matched_lens_terms": matched_lens,
        "is_direct_hit": close,
        "relevance": relevance,
    }


def classify_support_level(snapshot: SnapshotModel) -> str:
    if snapshot.direct_hits >= 3:
        return "direct"
    if snapshot.direct_hits:
        return "moderate"
    if any(record.matched_terms for record in snapshot.top_records):
        return "indirect"
    return "limited" if snapshot.combined_count else "none"


def build_evidence_note(snapshot: SnapshotModel, support_level: str) -> str:
    return (
        f"{snapshot.summary} {get_support_definition(support_level)} "
        f"Design validation: {snapshot.validation_status}."
    )


def format_source_counts(source_counts: dict) -> str:
    return " | ".join(f"{key}: {value}" for key, value in source_counts.items())
