"""Build an editable literature query around biological and functional concepts."""

import re
from collections import Counter

from domain_config import KNOWN_PHRASES, get_anchors

_STOP_WORDS = frozenset({
    "about", "across", "after", "also", "and", "are", "based", "been", "better",
    "between", "both", "can", "claim", "could", "design", "during", "expected",
    "for", "from", "had", "has", "have", "improved", "inspired", "its", "may",
    "might", "more", "our", "passive", "proposed", "should", "than", "that", "the",
    "their", "these", "this", "through", "under", "use", "using", "was", "were",
    "what", "which", "will", "with", "without", "would",
})


def terms(text: str) -> list[str]:
    words = re.findall(r"[^\W_]+(?:-[^\W_]+)*", text.casefold())
    return [word for word in words if len(word) > 2 and word not in _STOP_WORDS]


def _split(text: str) -> list[str]:
    return [part.strip().replace('"', '') for part in re.split(r"[,;\n]+", text) if part.strip()]


def _block(items: list[str]) -> str:
    quoted = [f'"{item}"' for item in list(dict.fromkeys(items))[:5] if item]
    if len(quoted) > 1:
        return "(" + " OR ".join(quoted) + ")"
    return next(iter(quoted), "")


def build_refined_query(
    preset: str,
    project: str,
    claim: str,
    lens: str,
    domain_mode: str | None = None,
    biological_model: str = "",
    target_function: str = "",
    application_context: str = "",
    mechanism_keywords: str = "",
    exclude_terms: str = "",
) -> str:
    anchors = get_anchors(domain_mode or preset)
    bio = _split(biological_model) or anchors["bio_model"][:3]
    function = _split(target_function) or anchors["function"][:3]
    mechanism = _split(mechanism_keywords)
    context = _split(application_context)
    clean_claim = re.sub(r"\s+", " ", claim.replace('"', '')).strip()
    phrases = sorted(
        (phrase for phrase in KNOWN_PHRASES if phrase in clean_claim.casefold()),
        key=lambda phrase: (-len(phrase), phrase),
    )
    keywords = [word for word, _ in Counter(terms(clean_claim)).most_common(5)]
    # Core concepts first. Context is only an anchor when the claim lacks a source or function.
    concepts = [values for values in (bio, function) if values]
    if len(concepts) < 2:
        secondary = mechanism or context or phrases
        existing = " ".join(part for values in concepts for part in values).casefold()
        secondary = [term for term in secondary if term.casefold() not in existing]
        if secondary:
            concepts.append(secondary)
    if not concepts:
        concepts = [[word] for word in keywords[:3]]
    elif len(concepts) == 1 and not (bio or function or mechanism or context) and len(phrases) == 1:
        phrase_words = set(terms(phrases[0]))
        extra = next((word for word in keywords if word not in phrase_words), "")
        if extra:
            concepts.append([extra])

    query = " AND ".join(block for values in concepts if (block := _block(values)))
    query = query or _block([clean_claim[:500]])
    excluded = _block(_split(exclude_terms))
    return f"{query} NOT {excluded}" if excluded else query
