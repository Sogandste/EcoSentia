from __future__ import annotations

import os
from threading import BoundedSemaphore
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from bias_checker import detect_biases
from domain_config import ALL_LENSES, LEGACY_BOTH, LENSES, SOURCES, requires_expert_verification
from literature import build_snapshot, retrieve
from logger import get_logger
from models import EvidencePayload, LensMatrixEntry, PromptPayload, ScanResult, SnapshotModel
from prompt_builder import build_evidence_aware_prompts
from query_builder import build_refined_query

APP_VERSION = "0.6.0"
SERVICE_NAME = "EcoSentia Evidence API"

load_dotenv()
log = get_logger(__name__, level=os.getenv("LOG_LEVEL", "INFO"))
MAX_WORKERS = max(1, int(os.getenv("ECOSENTIA_MAX_WORKERS", "5")))
_scan_slots = BoundedSemaphore(MAX_WORKERS)
_allowed_origins = [
    origin.strip() for origin in os.getenv(
        "ECOSENTIA_ALLOWED_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501"
    ).split(",") if origin.strip()
]
app = FastAPI(title=SERVICE_NAME, version=APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def _selection(payload: EvidencePayload) -> list[str]:
    if payload.sources is not None:
        return payload.sources
    if payload.source == "Both":
        return list(LEGACY_BOTH)
    if payload.source == "All":
        return list(SOURCES)
    return [payload.source]


def _query(payload: EvidencePayload) -> str:
    return build_refined_query(
        preset=payload.preset, project=payload.project, claim=payload.claim, lens=payload.lens,
        domain_mode=payload.domain_mode, biological_model=payload.biological_model or "",
        target_function=payload.target_function or "", application_context=payload.application_context or "",
        mechanism_keywords=payload.mechanism_keywords or "", exclude_terms=payload.exclude_terms or "",
    )


def _retrieve(payload: EvidencePayload, query: str) -> tuple[list[dict], dict]:
    if not _scan_slots.acquire(blocking=False):
        raise HTTPException(
            status_code=503, detail="The search service is busy. Wait a few seconds, then try again.",
            headers={"Retry-After": "3"},
        )
    try:
        return retrieve(query, _selection(payload), payload.max_results)
    finally:
        _scan_slots.release()


def _analyse(payload: EvidencePayload, lens: str, query: str, snapshot: SnapshotModel) -> LensMatrixEntry:
    label, question, stronger, weaker, action, boundary, _ = LENSES[lens]
    screened = [
        record for record in snapshot.top_records
        if record.matched_lens_terms and record.matched_claim_terms
    ]
    uncertainty = (
        "The title or abstract shares terms with your claim and this lens. Read the paper. Check what the "
        "researchers measured, what they compared, and whether the results apply to your design."
        if screened else
        "None of the results matched terms from both the claim and this lens. Check the full list of papers "
        "or try a search focused on this lens."
    )
    if snapshot.retrieval_status in ("unavailable", "partial"):
        uncertainty += " Some databases didn’t complete the search."
    next_steps = []
    missing = [
        label for value, label in (
            (payload.biological_model, "organism or biological model"),
            (payload.target_function, "measurable target function"),
            (payload.application_context, "operating conditions"),
        ) if not value
    ]
    if missing:
        next_steps.append(f"Fill in what you know and note what’s missing ({', '.join(missing)}).")
    if screened:
        next_steps.append(
            f"Open “{screened[0].title}”. Cite a passage and record what the researchers measured and under what conditions."
        )
    next_steps.append(action)
    return LensMatrixEntry(
        label=label, question=question, stronger_evidence=stronger, weaker_evidence=weaker,
        boundary=boundary, expert_review_required=requires_expert_verification(lens),
        human_actions=next_steps, evidence_ids=[record.id for record in screened],
        evidence_matches={record.id: record.matched_lens_terms for record in screened},
        uncertainty=uncertainty, detected_biases=detect_biases(payload.claim, lens=lens),
        query_used=query, support_level=snapshot.support_level,
        error=snapshot.summary if snapshot.retrieval_status == "unavailable" else None,
    )


@app.get("/")
def root() -> dict:
    return {"ok": True, "service": SERVICE_NAME, "version": APP_VERSION}


@app.get("/health")
def health() -> dict:
    return {
        **root(), "lenses": ALL_LENSES, "sources": SOURCES,
        "config": {
            "max_workers": MAX_WORKERS,
            "ncbi_api_key_configured": bool(os.getenv("NCBI_API_KEY")),
            "openalex_api_key_configured": bool(os.getenv("OPENALEX_API_KEY")),
            "ecosentia_email_configured": bool(os.getenv("ECOSENTIA_EMAIL")),
        },
    }


@app.post("/evidence/refine-query")
def refine_query(payload: EvidencePayload) -> dict:
    return {"ok": True, "refined_query": _query(payload)}


@app.post("/evidence/scan", response_model=ScanResult)
def scan(payload: EvidencePayload) -> ScanResult:
    query = payload.query_text or _query(payload)
    records, statuses = _retrieve(payload, query)
    snapshot = build_snapshot(records, statuses, payload.claim, payload.lens, payload.max_results)
    return ScanResult(ok=snapshot.retrieval_status != "unavailable", query_text=query, snapshot=snapshot)


@app.post("/evidence/prompts")
def prompts(payload: PromptPayload) -> dict:
    result = build_evidence_aware_prompts(
        payload.preset, payload.lens, payload.claim, payload.query_text, payload.snapshot,
    )
    return {"ok": True, "prompts": result}


@app.post("/evidence/scan-all-lenses")
def scan_all_lenses(payload: EvidencePayload) -> dict[str, Any]:
    query = payload.query_text or _query(payload)
    records, statuses = _retrieve(payload, query)
    selection = payload.lenses or ALL_LENSES
    snapshot = build_snapshot(records, statuses, payload.claim, "", max(len(records), 1))
    matrix = {}
    for lens in selection:
        lens_snapshot = build_snapshot(records, statuses, payload.claim, lens, max(len(records), 1))
        matrix[lens] = _analyse(payload, lens, query, lens_snapshot).model_dump()
    log.info("Literature scan: status=%s unique_records=%d lenses=%d",
             snapshot.retrieval_status, len(records), len(selection))
    return {
        "ok": snapshot.retrieval_status != "unavailable", "claim": payload.claim,
        "query_text": query, "pathway": payload.pathway, "snapshot": snapshot.model_dump(),
        "lens_matrix": matrix,
    }
