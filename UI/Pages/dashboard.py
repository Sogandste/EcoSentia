from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone

import requests
import streamlit as st

from domain_config import ALL_LENSES, LENSES, SOURCES
from Logic.Builder.reviewReport import build_report, reference_link, report_csv, report_html, table, text
from prompt_builder import build_evidence_aware_prompts
from query_builder import build_refined_query
from UI.Claim.Default import WORKED_EXAMPLES

PATHWAYS = {
    "biology_to_design": "Biology → Design",
    "challenge_to_biology": "Challenge → Biology",
}
PRESETS = {"custom": "Custom", "fog": "Fog harvesting", "ev": "Extracellular vesicles"}
JUDGMENTS = (
    "Unreviewed", "Insufficient information", "Context or analogy only",
    "Partial transfer evidence", "Target claim tested", "Conflicting findings",
)
INPUT_DEFAULTS = {
    "claim": "", "pathway": "biology_to_design", "preset": "custom", "biological_model": "",
    "target_function": "", "application_context": "", "mechanism_keywords": "", "exclude_terms": "",
}


def show_criteria(lens: str) -> None:
    label, question, stronger, weaker, _, boundary, _ = LENSES[lens]
    st.markdown(f"**{label}** · {question}")
    st.markdown(f"**Stronger evidence** · {stronger}\n\n**Weaker evidence** · {weaker}")
    st.caption(boundary)


def _save_widget(storage: dict, field: str, key: str) -> None:
    storage[field] = st.session_state[key]


def bind(storage: dict, field: str, prefix: str) -> dict:
    key = f"{prefix}_{field}"
    if key not in st.session_state:
        st.session_state[key] = storage[field]
    return {"key": key, "on_change": _save_widget, "args": (storage, field, key)}


def claim_fields(panel: str, state: dict) -> dict:
    data = state["inputs"]
    prefix = f"claim_{panel}"
    st.header("1. Write the claim")
    choices = ["Start with your own claim", *WORKED_EXAMPLES]
    example = st.selectbox("Examples and exercises", choices, key=f"{prefix}_example")
    if example in WORKED_EXAMPLES:
        case = WORKED_EXAMPLES[example]
        if st.button("Load example", key=f"{prefix}_load"):
            for field, initial in INPUT_DEFAULTS.items():
                data[field] = case.get(field, initial)
                st.session_state[f"{prefix}_{field}"] = data[field]
        st.caption(case["interpretation"])
        if citation := case.get("citation"):
            st.markdown(f"[{citation[0]}](https://doi.org/{citation[1]})")
    st.radio("Starting point", tuple(PATHWAYS), format_func=PATHWAYS.__getitem__,
             horizontal=True, **bind(data, "pathway", prefix))
    if data["pathway"] == "challenge_to_biology":
        st.caption("Describe what the design needs to do. Name a biological model if you have one.")
    else:
        st.caption("Start with a trait you observed. Describe what it could do in the design and under what conditions.")
    st.text_area("Design claim", placeholder="Describe what the design borrows from biology and what you expect it to do.",
                 height=110, max_chars=4000, **bind(data, "claim", prefix))
    with st.expander("Biological model and search terms"):
        st.selectbox("Preset", tuple(PRESETS), format_func=PRESETS.__getitem__, **bind(data, "preset", prefix))
        st.caption("Use the fog or extracellular vesicle preset to start with terms for that topic. "
                   "Type your own model or function to replace those preset terms. Use Custom for other topics.")
        left, right = st.columns(2)
        with left:
            st.text_input("Biological model", placeholder="e.g. lotus leaf", max_chars=240,
                          **bind(data, "biological_model", prefix))
            st.text_input("Mechanism keywords", placeholder="e.g. water repellency", max_chars=240,
                          **bind(data, "mechanism_keywords", prefix))
        with right:
            st.text_input("Target function", placeholder="e.g. particle removal", max_chars=240,
                          **bind(data, "target_function", prefix))
            st.text_input("Operating conditions", placeholder="e.g. outdoors in rain and dust", max_chars=240,
                          **bind(data, "application_context", prefix))
        st.text_input("Terms to exclude from Boolean searches", max_chars=240,
                      **bind(data, "exclude_terms", prefix))
    return {key: value.strip() for key, value in data.items()}


def _signature(data: dict) -> str:
    encoded = json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def post_scan(payload: dict) -> dict:
    api_base = os.getenv("ECOSENTIA_API_URL", "http://127.0.0.1:8000").rstrip("/")
    timeout = float(os.getenv("ECOSENTIA_HTTP_TIMEOUT", "35"))
    try:
        response = requests.post(
            f"{api_base}/evidence/scan-all-lenses", json=payload, timeout=(3, timeout),
        )
        response.raise_for_status()
        result = response.json()
        if not isinstance(result.get("snapshot"), dict) or not isinstance(result.get("lens_matrix"), dict):
            raise ValueError("Unexpected response.")
        return result
    except requests.Timeout as exc:
        raise RuntimeError("The search timed out. Try again with fewer databases.") from exc
    except requests.HTTPError as exc:
        status = exc.response.status_code
        message = (
            "The search service is busy. Wait a few seconds, then try again." if status == 503
            else f"The scan failed (HTTP {status}). Check your search settings and try again."
        )
        raise RuntimeError(message) from exc
    except requests.RequestException as exc:
        raise RuntimeError("EcoSentia couldn’t reach its search API. Check that the API is running, then try again.") from exc
    except (ValueError, AttributeError) as exc:
        raise RuntimeError("The search API returned an unexpected response. Check that the app and API versions match.") from exc


def render_source_status(snapshot: dict) -> None:
    show = {
        "complete": st.caption, "no_results": st.info, "partial": st.warning, "unavailable": st.error,
    }
    show[snapshot["retrieval_status"]](snapshot["summary"])
    with st.expander("Results by database", expanded=snapshot["retrieval_status"] in ("partial", "unavailable")):
        labels = {"ok": "Retrieved", "no_results": "No results", "unavailable": "Unavailable"}
        for source, status in snapshot["source_results"].items():
            st.markdown(f"**{source}** · {labels[status['status']]} · {status['count']} records")
            if status["detail"]:
                st.caption(status["detail"])
            st.code(status["query"], language=None)


def pool_table(audit: dict) -> tuple[dict, dict]:
    records = {record["id"]: record for record in audit["snapshot"]["top_records"]}
    numbers = {ref: f"R{index}" for index, ref in enumerate(records, 1)}
    lenses = {
        ref: ", ".join(item["label"] for item in audit["lens_matrix"].values() if ref in item["evidence_ids"])
        for ref in records
    }
    if records:
        st.markdown(table(
            ["Reference", "Database and publication type", "Shared claim terms", "Matching lenses"],
            [
                [
                    f"<strong>{numbers[ref]}</strong> · {reference_link(record)} "
                    f'<span class="es-muted">{text(record["year"] or "")}</span>',
                    text(f'{", ".join(record["sources"])} · {record["publication_type"] or "type unavailable"}'),
                    text(", ".join(record["matched_claim_terms"]) or "—"),
                    text(lenses[ref] or "Check the paper"),
                ]
                for ref, record in records.items()
            ],
        ), unsafe_allow_html=True)
        st.caption("Matches come from the title or abstract. Read the paper to see if the results apply to your design.")
    return records, numbers


def lens_review(panel: str, state: dict, audit: dict, records: dict, numbers: dict) -> None:
    st.header("3. Review the lenses")
    st.caption("Read the matching papers and record what they support.")
    matrix = audit["lens_matrix"]
    with st.expander("All lens questions"):
        st.markdown(table(
            ["Lens", "Question", "Records sharing claim and lens terms", "Your assessment"],
            [[text(entry["label"]), text(entry["question"]),
              text(", ".join(numbers[ref] for ref in entry["evidence_ids"]) or "—"),
              text(state["reviews"].get(lens, {}).get("assessment", JUDGMENTS[0]))]
             for lens, entry in matrix.items()],
        ), unsafe_allow_html=True)
    lens = st.selectbox("Lens to review", tuple(matrix), format_func=lambda key: matrix[key]["label"],
                        key=f"review_lens_{panel}_{state['signature']}")
    item = matrix[lens]
    with st.container(border=True):
        show_criteria(lens)
        st.caption(item["uncertainty"])
        if item["expert_review_required"]:
            st.warning("Have a qualified specialist review safety decisions. Write down who will review them and what they should check.")
        if item["evidence_ids"]:
            ref = st.selectbox(
                "Paper to review", item["evidence_ids"],
                format_func=lambda ref: f"{numbers[ref]} · {records[ref]['title']}",
                key=f"passage_{panel}_{state['signature']}_{lens}",
            )
            record = records[ref]
            st.markdown(reference_link(record), unsafe_allow_html=True)
            st.caption("Shared lens terms · " + ", ".join(item["evidence_matches"][ref]))
            with st.expander("Abstract", expanded=True):
                st.text(record["abstract"] or "The databases didn’t return an abstract. Open the paper to read it.")
        with st.expander("What to check next", expanded=True):
            for flag in item["detected_biases"]:
                if flag["bias"] != "No Strong Pattern Detected":
                    st.write(flag["explanation"])
            for index, action in enumerate(item["human_actions"], 1):
                st.write(f"{index}. {action}")

    review = state["reviews"].setdefault(lens, {"assessment": JUDGMENTS[0], "refs": [], "notes": ""})
    prefix = f"human_{panel}_{state['signature']}_{lens}"
    st.selectbox("Your assessment", JUDGMENTS, **bind(review, "assessment", prefix))
    st.multiselect("References you inspected", tuple(records),
                   format_func=lambda ref: f"{numbers[ref]} · {records[ref]['title']}",
                   **bind(review, "refs", prefix))
    st.text_area("Your evidence and reasoning",
                 placeholder="Cite a passage or figure. Note what the study compared, under which conditions, and what remains uncertain.",
                 **bind(review, "notes", prefix))

    with st.expander("Prompts and reading worksheets"):
        st.caption("Answer these questions yourself or copy them into an external AI assistant.")
        relevant = [records[ref] for ref in item["evidence_ids"]]
        prompts = build_evidence_aware_prompts(
            audit["inputs"]["preset"], lens, audit["claim"], audit["query_text"],
            {**audit["snapshot"], "top_records": relevant[:5]},
        )
        kinds = {
            "Claim-to-source table": "master_prompt", "Competing explanation": "counter_prompt",
            "Uncertainty map": "uncertainty_prompt", "Narrower claim": "redesign_prompt",
        }
        kind = st.radio("Template", list(kinds), horizontal=True, key=f"prompt_{panel}_{lens}")
        st.code(prompts[kinds[kind]], language=None, wrap_lines=True)


def export_review(panel: str, audit: dict, state: dict) -> None:
    st.header("4. Save your review")
    prefix = f"summary_{panel}_{state['signature']}"
    summary = state["review_summary"]
    st.text_area("Conflicts and trade-offs",
                 placeholder="Which findings disagree? Which trade-off matters most, and why?",
                 **bind(summary, "tradeoffs", prefix))
    st.text_area("Next decision and who needs to verify it",
                 placeholder="e.g. Check what the researchers compared the prototype against before changing the design.",
                 **bind(summary, "next_decision", prefix))
    report = build_report(audit, state, PATHWAYS[audit["pathway"]])
    files = [
        ("Printable report", report_html(report), "html", "text/html"),
        ("Evidence table", report_csv(report), "csv", "text/csv"),
        ("Full review (JSON)", json.dumps(report, indent=2, ensure_ascii=False), "json", "application/json"),
    ]
    for column, (label, content, extension, mime) in zip(st.columns(3), files):
        column.download_button(label, content, f"ecosentia-{panel.lower()}.{extension}", mime,
                               key=f"export_{panel}_{extension}")


def render_workflow(panel: str, state: dict) -> None:
    inputs = claim_fields(panel, state)
    st.header("2. Search the literature")
    st.caption("Run one search for all the lenses you choose.")
    settings = state.setdefault("settings", {"sources": list(SOURCES), "lenses": ALL_LENSES.copy(), "limit": 5})
    sources = st.multiselect("Literature sources", SOURCES, **bind(settings, "sources", f"settings_{panel}"))
    lenses = st.multiselect("Lenses to review", ALL_LENSES,
                            format_func=lambda key: LENSES[key][0], **bind(settings, "lenses", f"settings_{panel}"))
    with st.expander("Search and lens settings"):
        st.caption("PubMed covers biomedicine. Europe PMC includes life science papers and preprints. "
                   "OpenAlex covers many fields. Crossref returns citation records, some with abstracts.")
        limit = st.slider("Maximum records per source", 1, 15, **bind(settings, "limit", f"settings_{panel}"))
        selected_lens = st.selectbox("Preview a lens", ALL_LENSES, format_func=lambda key: LENSES[key][0],
                                     key=f"lens_preview_{panel}")
        show_criteria(selected_lens)
    if not inputs["claim"]:
        st.info("Write a claim or load an example to start a search.")
        return

    query_inputs = {key: value for key, value in inputs.items() if key != "pathway"}
    query_id = _signature(query_inputs)
    if state.get("query_id") != query_id:
        generated = build_refined_query(project="", lens="mechanism", **query_inputs)
        state["query_id"] = query_id
        state["query"] = {"query": generated[:1500]}
    with st.expander("View or edit the query"):
        st.text_area("Search query", max_chars=1500, **bind(state["query"], "query", f"query_{panel}_{query_id}"))
        st.caption("Start with the model and function. Add mechanism or context terms to narrow the search. "
                   "Crossref uses keywords. The report shows the query sent to each database.")

    payload = {
        **inputs, "query_text": state["query"]["query"].strip(), "sources": sources,
        "lenses": lenses, "max_results": limit,
    }
    signature = _signature(payload)
    previous = state.get("audit") if state.get("signature") == signature else None
    if not sources or not lenses or not payload["query_text"]:
        st.caption("Choose at least one database and one lens, and enter a query.")
    label = "Run evidence scan" if previous is None else "Run evidence scan again"
    if st.button(label, type="primary", key=f"run_{panel}",
                 disabled=not (sources and lenses and payload["query_text"])):
        try:
            with st.spinner("Searching the selected databases…"):
                result = post_scan(payload)
            if previous and previous["snapshot"]["top_records"] and result["snapshot"]["retrieval_status"] == "unavailable":
                st.warning("The new search failed. You’re viewing your previous results and notes.")
                render_source_status(result["snapshot"])
            else:
                result["scanned_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                result["inputs"] = inputs
                current_ids = {record["id"] for record in result["snapshot"]["top_records"]}
                if previous:
                    previous_ids = {record["id"] for record in previous["snapshot"]["top_records"]}
                    if current_ids != previous_ids:
                        st.info("The search returned a different set of papers. Check which papers you marked as read.")
                        for lens, review in state["reviews"].items():
                            review["refs"] = [ref for ref in review["refs"] if ref in current_ids]
                            key = f"human_{panel}_{signature}_{lens}_refs"
                            st.session_state.pop(key, None)
                else:
                    state["reviews"] = {}
                    state["review_summary"] = {"tradeoffs": "", "next_decision": ""}
                    for key in list(st.session_state):
                        if key.startswith((f"human_{panel}_{signature}_", f"summary_{panel}_{signature}_")):
                            del st.session_state[key]
                state.update(audit=result, signature=signature)
                previous = result
        except RuntimeError as exc:
            st.error(str(exc))
    if previous is None:
        if state.get("audit"):
            st.info("The inputs changed. Run a fresh scan to review the current claim.")
        return

    render_source_status(previous["snapshot"])
    st.subheader("References by claim and lens")
    records, numbers = pool_table(previous)
    lens_review(panel, state, previous, records, numbers)
    export_review(panel, previous, state)


def dashboard(workspace: dict, comparison: bool) -> None:
    panel = "Single"
    if comparison:
        left, right = st.columns(2)
        for column, key in ((left, "A"), (right, "B")):
            saved = workspace.get(key, {})
            with column:
                st.markdown(f"**Claim {key}**")
                st.text(saved.get("inputs", {}).get("claim") or "No claim entered.")
                if audit := saved.get("audit"):
                    st.caption(f"Last scan · {audit['snapshot']['combined_count']} unique references")
        panel = st.radio("Work on claim", ["A", "B"], horizontal=True)
    state = workspace.setdefault(panel, {"inputs": INPUT_DEFAULTS.copy()})
    render_workflow(panel, state)
