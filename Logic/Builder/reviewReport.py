import csv
import io
from html import escape
from urllib.parse import urlsplit


def safe_url(url: str) -> str:
    try:
        parts = urlsplit(url)
        if parts.scheme in ("https", "http") and parts.hostname and not parts.username:
            return url
    except ValueError:
        pass
    return ""


def reference_link(record: dict) -> str:
    title = escape(record["title"])
    url = safe_url(record["url"])
    if not url:
        return title
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{title}</a>'


def text(value) -> str:
    return escape(str(value if value is not None else ""))


def table(headers: list[str], rows: list[list[str]]) -> str:
    headings = "".join(f'<th scope="col">{text(label)}</th>' for label in headers)
    lines = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return (
        f'<div class="es-scroll"><table class="es-table"><thead><tr>{headings}</tr></thead>'
        f'<tbody>{lines}</tbody></table></div>'
    )


def build_report(audit: dict, state: dict, pathway: str) -> dict:
    snapshot = audit["snapshot"]
    refs = [
        {key: value for key, value in record.items() if key not in ("score", "is_direct_hit")}
        for record in snapshot["top_records"]
    ]
    reviewed = {
        lens: state["reviews"].get(lens, {"assessment": "Unreviewed", "refs": [], "notes": ""})
        for lens in audit["lens_matrix"]
    }
    return {
        "title": "EcoSentia claim review", "scanned_at_utc": audit["scanned_at_utc"],
        "claim": audit["claim"], "pathway": pathway,
        "translation_inputs": audit["inputs"], "query": audit["query_text"],
        "retrieval_status": snapshot["retrieval_status"], "retrieval_summary": snapshot["summary"],
        "source_results": snapshot["source_results"], "references": refs,
        "automated_lens_review": {
            lens: {key: value for key, value in item.items() if key != "support_level"}
            for lens, item in audit["lens_matrix"].items()
        },
        "researcher_review": reviewed, "tradeoffs": state["review_summary"]["tradeoffs"],
        "next_decision": state["review_summary"]["next_decision"],
    }


def report_html(report: dict) -> str:
    references = {record["id"]: record for record in report["references"]}
    numbers = {ref: f"R{index}" for index, ref in enumerate(references, 1)}
    sources = table(["Source", "Status", "Query", "Note"], [
        [text(source), text(status["status"].replace("_", " ")),
         text(status["query"]), text(status["detail"])]
        for source, status in report["source_results"].items()
    ])
    screening = []
    for lens, item in report["automated_lens_review"].items():
        review = report["researcher_review"][lens]
        candidates = "; ".join(
            f'<a href="#{numbers[ref]}">{numbers[ref]}</a> ({text(", ".join(item["evidence_matches"][ref]))})'
            for ref in item["evidence_ids"]
        )
        inspected = ", ".join(numbers[ref] for ref in review["refs"])
        steps = "".join(f"<li>{text(action)}</li>" for action in item["human_actions"])
        patterns = " ".join(
            flag["explanation"] for flag in item["detected_biases"] if flag["bias"] != "No Strong Pattern Detected"
        )
        expert = "<p><strong>Qualified specialist review required for safety decisions.</strong></p>" if item["expert_review_required"] else ""
        screening.append(f"""
        <section>
        <h3>{text(item["label"])}</h3>
        <p>{text(item["question"])}</p>{expert}
        <p><strong>Stronger evidence</strong> · {text(item["stronger_evidence"])}</p>
        <p><strong>Weaker evidence</strong> · {text(item["weaker_evidence"])}</p>
        <p>{text(item["boundary"])}</p>
        <p><strong>Candidate text matches</strong> · {candidates or "None in this scan"}</p>
        <p><strong>Uncertainty</strong> · {text(item["uncertainty"])}</p>
        <p>{text(patterns)}</p><ul>{steps}</ul>
        <p><strong>Researcher’s assessment</strong> · {text(review["assessment"])}</p>
        <p><strong>Inspected references</strong> · {text(inspected or "None recorded")}</p>
        <p class="notes">{text(review["notes"])}</p>
        </section>""")
    bibliography = "".join(
        f'<li id="{numbers[ref]}"><strong>{numbers[ref]}</strong> · {reference_link(record)} '
        f'({text(record["year"] or "year unavailable")})'
        f'<p>{text(", ".join(record["sources"]))} · {text(record["publication_type"] or "type unavailable")}</p>'
        f'<p>{text(record["excerpt"] or "Abstract excerpt unavailable.")}</p></li>'
        for ref, record in references.items()
    )
    inputs = "".join(
        f'<li><strong>{text(field.replace("_", " ").capitalize())}</strong> · {text(value)}</li>'
        for field, value in report["translation_inputs"].items()
        if field not in ("claim", "pathway") and value
    )
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{text(report['title'])}</title>
<style>
body{{font:16px/1.55 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#172522}}
h1,h2,h3{{line-height:1.2}} a{{color:#146346}} .es-scroll{{overflow:auto}}
table{{width:100%;border-collapse:collapse}} th,td{{border:1px solid #a9bcb4;padding:.5rem;text-align:left}}
section{{border-bottom:1px solid #a9bcb4;padding:.5rem 0}} .notes{{white-space:pre-wrap}}
@media print{{button{{display:none}} a{{color:#172522}}}}
</style>
<body><button type="button" onclick="window.print()">Print or save PDF</button>
<h1>{text(report["title"])}</h1>
<p>{text(report["scanned_at_utc"])} · {text(report["pathway"])}</p>
<h2>Design claim</h2><p>{text(report["claim"])}</p><ul>{inputs}</ul>
<h2>Search and coverage</h2><p>{text(report["query"])}</p><p>{text(report["retrieval_summary"])}</p>{sources}
<h2>Claim-to-evidence review</h2>
<p>EcoSentia screens text for topical relevance. Experimental validation and expert decisions require human assessment.</p>
{"".join(screening)}
<h2>Trade-offs and next decision</h2>
<p class="notes">{text(report["tradeoffs"] or "No trade-offs recorded.")}</p>
<p class="notes">{text(report["next_decision"] or "No decision recorded.")}</p>
<h2>Retrieved references</h2><ol>{bibliography}</ol>
</body></html>"""


def report_csv(report: dict) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow([
        "Claim", "Lens", "Retrieved reference", "DOI", "URL", "Indexed in", "Lens terms",
        "Uncertainty", "Researcher assessment", "Researcher inspected IDs", "Notes",
        "Expert review required", "Trade-offs", "Next decision",
    ])
    records = {record["id"]: record for record in report["references"]}
    for lens, item in report["automated_lens_review"].items():
        review = report["researcher_review"][lens]
        for ref in item["evidence_ids"] or [""]:
            record = records.get(ref, {})
            row = [
                report["claim"], item["label"], record.get("title", ""), record.get("doi", ""),
                safe_url(record.get("url", "")), ", ".join(record.get("sources", [])),
                ", ".join(item["evidence_matches"].get(ref, [])), item["uncertainty"],
                review["assessment"], ", ".join(review["refs"]), review["notes"],
                "Yes" if item["expert_review_required"] else "No", report["tradeoffs"], report["next_decision"],
            ]
            writer.writerow([
                "'" + cell if cell.lstrip().startswith(("=", "+", "-", "@")) or cell.startswith(("\r", "\t"))
                else cell for cell in row
            ])
    return output.getvalue().encode("utf-8-sig")
