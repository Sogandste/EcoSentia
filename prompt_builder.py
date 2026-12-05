"""Write reading prompts from the audit’s lens criteria."""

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
    ) or "- Add papers you’ve read."
    context = (
        f"Claim: {claim}\n"
        f"Lens: {label}\nQuestion: {question}\n"
        f"Search query: {query_text}\n"
        f"Search results: {evidence_note}\n"
        f"Papers to check\n{references}\n\n"
        "Use the sources I provide. For each inference, cite a passage and state the study conditions. "
        "Say which papers you couldn’t access and which inferences lack support. "
        "Point out decisions that need a specialist."
    )
    return {
        "support_level": scan.support_level,
        "evidence_note": evidence_note,
        "detected_biases": detect_biases(claim, lens=lens),
        "destination": "Use this as a reading worksheet or copy it into an external AI assistant.",
        "master_prompt": (
            f"{context}\n\nMake a table. For each paper, show what the researchers found, what they compared, "
            f"and under what conditions. Say what’s uncertain and what still needs testing in the design.\n"
            f"Stronger evidence: {stronger}\nWeaker evidence: {weaker}"
        ),
        "counter_prompt": (
            f"{context}\n\nGive one other explanation for the result. Name an observation that could help choose "
            "between the explanations. Cite any findings that conflict."
        ),
        "uncertainty_prompt": (
            f"{context}\n\nList what the researchers measured and what remains uncertain. "
            f"Which unknown could change the decision?\nWhat to check next: {action}"
        ),
        "redesign_prompt": (
            f"{context}\n\nWrite a narrower claim the researcher can test. Name the conditions and what to "
            "compare the design against. List the assumptions that still need checking."
        ),
        "look_for": [stronger, action],
    }
