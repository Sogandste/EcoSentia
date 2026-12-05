"""API contracts for evidence retrieval, lens analysis, and prompt templates."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from domain_config import ALL_LENSES, SOURCES, SUPPORT_BASIS, VALIDATION_STATUS

VALID_LENSES = tuple(ALL_LENSES)
VALID_SOURCES = ("Both", "All", *SOURCES)
VALID_PRESETS = ("fog", "ev", "custom")


class TopRecord(BaseModel):
    id: str = ""
    title: str = ""
    source: str = ""
    sources: list[str] = Field(default_factory=list)
    url: str = ""
    year: int | None = None
    doi: str = ""
    publication_type: str = ""
    abstract: str = ""
    excerpt: str = ""
    matched_terms: list[str] = Field(default_factory=list)
    matched_claim_terms: list[str] = Field(default_factory=list)
    matched_lens_terms: list[str] = Field(default_factory=list)
    relevance: str = ""
    validation_status: str = VALIDATION_STATUS
    # Retained for clients using the old lexical ranking.
    score: float | None = None
    is_direct_hit: bool = False

    @field_validator("url", mode="before")
    @classmethod
    def normalize_url(cls, value: str | None) -> str:
        return value or ""


class SourceResult(BaseModel):
    status: Literal["ok", "no_results", "unavailable"]
    count: int = 0
    query: str = ""
    detail: str = ""
    code: str | None = None


class SnapshotModel(BaseModel):
    combined_count: int = 0
    direct_hits: int = 0
    support_level: str = "none"
    support_basis: str = SUPPORT_BASIS
    summary: str = "No summary available."
    top_titles: list[str] = Field(default_factory=list)
    top_records: list[TopRecord] = Field(default_factory=list)
    retrieval_status: Literal["complete", "partial", "unavailable", "no_results"] = "no_results"
    source_results: dict[str, SourceResult] = Field(default_factory=dict)
    validation_status: str = VALIDATION_STATUS


class EvidencePayload(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    session_id: str = "streamlit"
    preset: str = "fog"
    project: str = ""
    claim: str = Field(min_length=1, max_length=4000)
    lens: str = "mechanism"
    lenses: list[str] | None = Field(default=None, min_length=1, max_length=len(ALL_LENSES))
    source: str = "Both"
    sources: list[str] | None = Field(default=None, min_length=1, max_length=len(SOURCES))
    max_results: int = Field(default=5, ge=1, le=15)
    query_text: str | None = Field(default=None, max_length=1500)
    domain_mode: str | None = None
    pathway: Literal["biology_to_design", "challenge_to_biology"] = "biology_to_design"
    biological_model: str | None = Field(default="", max_length=240)
    target_function: str | None = Field(default="", max_length=240)
    application_context: str | None = Field(default="", max_length=240)
    mechanism_keywords: str | None = Field(default="", max_length=240)
    exclude_terms: str | None = Field(default="", max_length=240)

    @field_validator("lens")
    @classmethod
    def normalize_lens(cls, value: str) -> str:
        value = value.lower()
        return value if value in VALID_LENSES else "mechanism"

    @field_validator("lenses")
    @classmethod
    def validate_lenses(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        values = list(dict.fromkeys(value.strip().lower() for value in values))
        if any(value not in VALID_LENSES for value in values):
            raise ValueError("Select known evaluation lenses.")
        return values

    @field_validator("source")
    @classmethod
    def normalize_source(cls, value: str) -> str:
        names = {name.casefold(): name for name in VALID_SOURCES}
        if value.casefold() not in names:
            raise ValueError("Select a known literature source.")
        return names[value.casefold()]

    @field_validator("sources")
    @classmethod
    def normalize_sources(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        names = {name.casefold(): name for name in SOURCES}
        if any(value.strip().casefold() not in names for value in values):
            raise ValueError("Select known literature sources.")
        return list(dict.fromkeys(names[value.strip().casefold()] for value in values))

    @field_validator("preset")
    @classmethod
    def normalize_preset(cls, value: str) -> str:
        value = value.lower()
        return value if value in VALID_PRESETS else "custom"


class PromptPayload(BaseModel):
    preset: str
    lens: str
    claim: str
    query_text: str
    snapshot: dict[str, Any]


class ScanResult(BaseModel):
    ok: bool = True
    query_text: str
    snapshot: SnapshotModel


class LensMatrixEntry(BaseModel):
    support_level: str = "none"
    detected_biases: list[dict[str, str]] = Field(default_factory=list)
    query_used: str = ""
    error: str | None = None
    label: str
    question: str
    stronger_evidence: str
    weaker_evidence: str
    boundary: str
    expert_review_required: bool = False
    human_actions: list[str]
    evidence_ids: list[str]
    evidence_matches: dict[str, list[str]]
    uncertainty: str
    validation_status: str = VALIDATION_STATUS
