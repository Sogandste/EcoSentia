"""Generate optional handoff prompts from the same lens criteria used in the audit."""

from bias_checker import detect_biases
from domain_config import LENSES
from evidence_utils import build_evidence_note
from models import SnapshotModel


def build_evidence_aware_prompts(
    preset: str,
    lens: str,
    claim: str,
    query_text: str,
    snapshot: dict,
) -> dict:

    lens = (lens or "mechanism").strip().lower()
    label, question, stronger, weaker, action, _, _ = LENSES.get(lens, LENSES["mechanism"])
    scan = SnapshotModel.model_validate(snapshot or {})
    evidence_note = build_evidence_note(scan, scan.support_level)
    references = "\n".join(
        f"- [{record.id}] {record.title} ({record.year or 'year unavailable'}) {record.url}"
        for record in scan.top_records[:5]
    ) or "- Add sources you have opened and screened."
    context = (
        f"Claim to examine: {claim}\n"
        f"Lens: {label}\nQuestion: {question}\n"
        f"Search query: {query_text}\n"
        f"Retrieval context: {evidence_note}\n"
        f"Candidate references for human verification:\n{references}\n\n"
        "Use text from the sources I provide. Identify the specific passage and study conditions for each inference. "
        "Mark inaccessible sources and unsupported inferences explicitly. Flag decisions that need expert review."
    )
    return {
        "support_level": scan.support_level,
        "evidence_note": evidence_note,
        "detected_biases": detect_biases(claim, lens=lens),
        "destination": "Copy into an external AI assistant, or use as a reading worksheet.",
        "master_prompt": (
            f"{context}\n\nBuild a claim-to-source table with observed result, comparator, conditions, "
            f"uncertainty and transfer gap.\nStronger evidence: {stronger}\nWeaker evidence: {weaker}"
        ),
        "counter_prompt": (
            f"{context}\n\nGive one plausible competing explanation, one observation that could distinguish it, "
            "and any conflicting findings in the supplied text."
        ),
        "uncertainty_prompt": (
            f"{context}\n\nList what the sources measured, what they leave uncertain, "
            f"and which uncertainty could change the decision.\nHuman follow-up: {action}"
        ),
        "redesign_prompt": (
            f"{context}\n\nSuggest a narrower, testable claim that states the actual conditions and comparator. "
            "List the assumptions the researcher would still need to check."
        ),
        "look_for": [stronger, action],
    }
