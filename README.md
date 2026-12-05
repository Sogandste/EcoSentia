# EcoSentia

EcoSentia helps researchers, designers, and students check a biomimetic design
claim against the research literature. The Checkpoint finds papers, shows what
matched the claim, and gives you a place to record what you can verify.

[Hugging Face Space](https://huggingface.co/spaces/Sogandste/EcoSentia) ·
[Report an issue](https://github.com/Sogandste/EcoSentia/issues) ·
[Run locally](#local-installation)

The Hugging Face Space has its own deployment. To try changes from a pull
request, check out its branch and run the app locally.

## EcoSentia Framework

A design can resemble a biological structure and work through a different
mechanism. A result from one species, material, or scale can also lose its
meaning when transferred to a new setting. EcoSentia gives you questions to
ask about that transfer and a report that shows how you reached your
assessment.

For a classroom exercise, have students read one or two papers and explain
their assessment with a passage, a comparison, and a limitation. When
comparing claims, use the same search settings or record what changed.

## Checkpoint Workflow

```mermaid
flowchart LR
    B["Biology → Design"] --> F["Write the claim"]
    C["Challenge → Biology"] --> F
    F --> S["Search the literature"]
    S --> R["Review the lenses"]
    R --> E["Save your review"]
```

1. **Write the claim.** Start with a trait or a design problem. Describe the
   organism, how the trait might work in the design, and the conditions you
   want to test.
2. **Search the literature.** Pick your databases and lenses. One search
   finds papers for all selected lenses and combines duplicate records.
3. **Review the lenses.** Open the papers, check what the studies tested, and
   record what they support. Note disagreements and decisions that need a
   specialist.
4. **Save your review.** Download a printable HTML report, a CSV evidence table,
   or the full review as JSON.

## Analytical Lenses

| Lens | Question to ask |
| --- | --- |
| Mechanism | How does the proposed mechanism produce the result? |
| Context | Under what conditions would the biological trait work in this design? |
| Scale | Does it still work at the proposed size or throughput? |
| Manufacturability | Can you make the feature repeatedly with the proposed materials and tolerances? |
| Safety | What harms could arise under realistic exposure and failure conditions? |
| Biological accuracy | Does the evidence support the description of the organism, trait, and function? |
| Evidence quality and uncertainty | Which studies can you rely on for this claim? What’s still uncertain? |
| Environmental sustainability | How does the design compare with a baseline over its life cycle? |
| Ethics and social impact | Who benefits, who bears the burden, and whose input is needed? |

Each lens shows examples of stronger and weaker evidence. A qualified
specialist should review safety decisions.

## Translation-Risk Flags

EcoSentia checks the wording of a claim for patterns worth a closer look.
For example, a claim might name a biological shape and leave the mechanism
unspecified, or assume a result holds in a different environment. Use the
flags to decide what to check in the papers. Some issues will fall outside
the wording rules.

## Structured Prompt Outputs

Answer the prompts as a reading worksheet or copy them into an external AI
assistant.

- **Claim-to-source table.** Record what each study found, what it compared,
  and under what conditions.
- **Competing explanation.** Ask what else could account for the result.
- **Uncertainty map.** Identify the unknowns that could change the decision.
- **Narrower claim.** Rewrite the claim in terms you can test.

## Interpretation States

The original research framework used three labels. **Grounded** described a
claim that aligned more closely with the literature. **Simulate** marked a
claim worth exploring with open assumptions. **AI Blindspot** called
attention to gaps that could be easy to overlook. In the current app, you
record your own assessment for each lens after reading the evidence.

## Demonstration Cases

The app includes examples with sources on lotus self-cleaning, gecko
adhesion, and fog collection in cactus. There is also a classroom exercise
that asks students to examine a claim about gecko-inspired adhesion across
all surfaces and scales. The fog harvesting and extracellular vesicle presets
provide starting terms for searches in those areas.

## Evidence Interpretation

The search matches words in titles and abstracts. A paper can share the
claim’s terms and still examine a different species, scale, or material.
Read its methods and results to see what the researchers measured and
whether the comparison applies to your design.

The results show each database’s query and status. An unavailable database
and a search with zero results have separate statuses. Crossref uses a
bibliographic keyword search.

## Limitations and Prohibited Interpretation

Database coverage, indexing, search terms, and record limits shape the
results. A relevant study can be missing. Wording checks can also miss a
risk or flag language that has an adequate explanation in the paper.

Base claims about prototype readiness on physical tests. Clinical,
regulatory, and safety decisions require the relevant evidence and qualified
review.

## Reproducible Evaluation

Save the JSON report to keep the claim, queries, source statuses, retrieval
time, paper list, and your assessment. Record the per-source result limit
separately when comparing searches.

Run `python -m pytest -q` for the software tests. They use simulated provider
responses to check outages, retries, deduplication, and links between lens
findings and references.

## Research Design

The project combines a bibliometric study of AI in biomimetics, the
Checkpoint software, and formative feedback from experts. The feedback
covers usability, clarity, and how the app supports critical review.
Establishing whether EcoSentia improves research decisions requires user
studies with independent assessment and documented design cases.

## Two-Layer Architecture

The research framework separates two jobs. Search and analysis tools gather
and process information. The Checkpoint helps people review the results and
document their decisions.

In this repo, the FastAPI service handles literature searches and lens
screening. The Streamlit app collects the claim, displays the review, and
exports the report.

## Local Installation

```bash
git clone https://github.com/Sogandste/EcoSentia.git
cd EcoSentia
python -m venv .venv
```

If you’re reviewing a pull request, switch to its branch before installing.
Activate the environment with `source .venv/bin/activate` on macOS or Linux,
or `.venv\Scripts\activate` on Windows. Then install the dependencies.

```bash
python -m pip install -r requirements.txt
```

Start the API in one terminal.

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Start Streamlit in another terminal with the same environment active. Open
the local URL Streamlit prints.

```bash
python -m streamlit run app.py
```

## Configuration and API Use

For separate deployments, set `ECOSENTIA_API_URL` on the Streamlit host to the
deployed API base URL.

The search supports PubMed, Europe PMC, OpenAlex, and Crossref. Optional API
settings include `ECOSENTIA_EMAIL`, `NCBI_API_KEY`, `OPENALEX_API_KEY`, and
`ECOSENTIA_MAX_WORKERS`. Keep keys in environment variables or your host’s
secret store.

The `/evidence/scan-all-lenses` endpoint accepts `sources` and `lenses` lists.
Existing integrations can still send `source: "Both"` for PubMed and OpenAlex.

## Repository Structure

| Path | What it contains |
| --- | --- |
| `app.py`, `UI/Pages/` | Streamlit entry point and review screens |
| `api.py`, `literature.py` | Search API and literature providers |
| `domain_config.py`, `prompt_builder.py` | Lens criteria and prompt templates |
| `Logic/Builder/reviewReport.py` | HTML, CSV, and JSON report data |
| `tests/` | Software tests |
| `EcoSentia.R` | Bibliometric analysis |

## Research Status

EcoSentia is a research prototype. Expert feedback informs changes to the
software. Physical performance, clinical efficacy, safety, and regulatory
decisions require their own evidence and review.

## Citation

> **EcoSentia: A Human-Centric Governance Framework for Evidence-Aware
> AI-Assisted Biomimetic Design.**  
> Software repository: <https://github.com/Sogandste/EcoSentia>

## Contributing

Open an issue or pull request. For changes to search or screening behavior,
include a claim that shows the difference and explain how you tested it.

## License

This project uses the [MIT License](LICENSE).

## Previous Checkpoint Walkthrough

These recordings show the version 0.5 interface. The steps above describe
the current version.

![Choosing a preset and literature sources in version 0.5](configuration-1.gif)

![Editing the search query in version 0.5](step1.gif)

![Reviewing search results and exports in version 0.5](step2-3-4.gif)
