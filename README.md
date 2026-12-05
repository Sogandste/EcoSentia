<div align="center">

# EcoSentia

### A Human-Centric Governance Framework for Evidence-Aware AI-Assisted Biomimetic Design

<br>

[![Framework](https://img.shields.io/badge/Framework-Human--Centric-e59aa5?style=for-the-badge)](#ecosentia-framework)
[![Evidence](https://img.shields.io/badge/Evidence-Four%20sources-ebb184?style=for-the-badge)](#evidence-interpretation)
[![Lenses](https://img.shields.io/badge/Analytical%20Lenses-Nine-e3a377?style=for-the-badge)](#analytical-lenses)
[![Status](https://img.shields.io/badge/Status-Research%20Prototype-c2c9d4?style=for-the-badge)](#research-status)
[![License](https://img.shields.io/badge/License-MIT-d9dde5?style=for-the-badge)](#license)

<br>

**Evaluate evidence. Expose assumptions. Map uncertainty. Retain human judgment.**

<br>

[Access the Checkpoint](https://huggingface.co/spaces/Sogandste/EcoSentia)
&nbsp;&nbsp;·&nbsp;&nbsp;
[Explore the Repository](https://github.com/Sogandste/EcoSentia)
&nbsp;&nbsp;·&nbsp;&nbsp;
[Report an Issue](https://github.com/Sogandste/EcoSentia/issues)

</div>

---


## Table of Contents

- [EcoSentia Framework](#ecosentia-framework)
- [Why EcoSentia?](#why-ecosentia)
- [Checkpoint Workflow](#checkpoint-workflow)
- [Analytical Lenses](#analytical-lenses)
- [Translation-Risk Flags](#translation-risk-flags)
- [Structured Prompt Outputs](#structured-prompt-outputs)
- [Interpretation States](#interpretation-states)
- [Demonstration Cases](#demonstration-cases)
- [Evidence Interpretation](#evidence-interpretation)
- [Reproducible Evaluation](#reproducible-evaluation)
- [Research Design](#research-design)
- [Two-Layer Architecture](#two-layer-architecture)
- [Intended Users](#intended-users)
- [Appropriate Use](#appropriate-use)
- [Limitations and Prohibited Interpretation](#limitations-and-prohibited-interpretation)
- [Local Installation](#local-installation)
- [Configuration and API Use](#configuration-and-api-use)
- [Repository Structure](#repository-structure)
- [Research Status](#research-status)
- [Citation](#citation)
- [Contributing](#contributing)
- [Responsible Use](#responsible-use)
- [License](#license)
- [Previous Checkpoint Walkthrough](#previous-checkpoint-walkthrough)





## EcoSentia Framework

EcoSentia is a human-centric governance framework for critically examining
AI-generated biomimetic design claims before they are interpreted as
scientifically grounded, functionally validated, or design-ready.

Its software implementation, the **EcoSentia Checkpoint**, introduces
structured cognitive friction into AI-assisted biomimetic reasoning. It helps
users retrieve related literature, inspect evidence signals, identify
translation risks, map uncertainty, and refine claims while keeping final
interpretation under accountable human judgment.

> EcoSentia does not determine whether a biomimetic claim is true. It structures
> the questions, evidence, risks, and uncertainties that humans should examine
> before acting on that claim.

---

## Why EcoSentia?

AI systems can rapidly produce convincing biological analogies and design
proposals. Fluency, however, may conceal important limitations:

| Potential limitation | Critical question |
|:---|:---|
| Biological resemblance without mechanism | Does the proposed function follow from an identified mechanism? |
| Incomplete evidence alignment | Do the retrieved studies directly support the evaluated claim? |
| Context omission | Will the biological strategy remain meaningful outside its original conditions? |
| Scale-dependent failure | Does the principle survive transfer across spatial, temporal, or organizational scales? |
| Manufacturing assumptions | Can the concept be fabricated reproducibly and maintained in practice? |
| Safety silence | Are biological, environmental, clinical, or regulatory risks acknowledged? |

EcoSentia makes these issues visible before an AI-generated statement is treated
as a validated design proposition.

---

## Checkpoint Workflow

The Checkpoint starts with a biological trait or a design challenge. Both paths
lead to biological translation. Formulate a claim that links a mechanism and
target function under stated conditions.

```mermaid
flowchart LR
    B["Biology → Design"] --> F["Frame the claim"]
    C["Challenge → Biology"] --> F
    F --> S["Screen the literature"]
    S --> R["Review the lenses"]
    R --> E["Export your reasoning"]
```

1. **Frame the claim.** Identify the biological model, target function and
   operating conditions. This gives you a claim that can be examined.
2. **Screen the literature.** Run one scan for the selected lenses. PubMed,
   Europe PMC, OpenAlex and Crossref contribute to a shared pool of deduplicated
   records with source status and search provenance.
3. **Review the lenses.** Follow the text matches, apply the lens criteria and
   record the papers you inspected, open uncertainties and expert decisions.
4. **Export your reasoning.** Save a printable HTML report, an evidence CSV or
   the complete audit as JSON.

---

## Analytical Lenses

| Lens | What it examines | Representative concern |
|:---|:---|:---|
| **Mechanism** | Whether the proposed function is connected to an identified biological or engineering mechanism | Form is transferred without causal explanation |
| **Context** | Whether ecological, physiological, environmental, and operational conditions are considered | A biological strategy is removed from the conditions enabling it |
| **Scale** | Whether the principle remains meaningful across spatial, temporal, material, or organizational scales | Scale-dependent behavior is assumed to remain unchanged |
| **Manufacturability** | Whether fabrication, reproducibility, durability, maintenance, and deployment are acknowledged | Practical implementation is implied without fabrication evidence |
| **Safety** | Whether biological, environmental, toxicological, clinical, ethical, and regulatory concerns are addressed | High-impact applications are described without relevant safety boundaries |

These lenses are diagnostic structures for human reasoning. They are not
automated validation criteria.

---

## Translation-Risk Flags

The Checkpoint uses rule-based screening to identify issues that may be hidden
by confident or oversimplified language.

| Risk flag | Interpretation |
|:---|:---|
| **Morphology Overreach** | Visible biological form or surface resemblance is treated as sufficient evidence of functional transfer |
| **Mechanism Gap** | The claimed outcome is not adequately connected to a defined mechanism |
| **Context Transfer Risk** | Relevant biological, environmental, physiological, or operational conditions are omitted |
| **Scale Neglect** | The claim assumes transfer across scales without examining scale-dependent constraints |
| **Manufacturability Assumption** | Fabrication, reproducibility, durability, maintenance, or cost is implied rather than demonstrated |
| **Safety Silence** | Relevant toxicity, exposure, immune, environmental, ethical, or regulatory concerns are not addressed |

A flag indicates a question requiring investigation. It does not prove that a
claim is incorrect.

The absence of a flag does not establish scientific validity, feasibility, or
safety.

---

## Structured Prompt Outputs

For the selected lens, the Checkpoint provides four templates. Copy them into an
external AI assistant or use them as a reading worksheet.

<table>
<tr>
<td width="50%" valign="top">

### Evaluation

Examines evidence alignment, mechanism, context, assumptions, and limitations.

</td>
<td width="50%" valign="top">

### Counter-Prompt

Challenges the claim through failure modes, contradictory evidence, and
alternative explanations.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Uncertainty Mapping

Separates established evidence from inference, unresolved assumptions, and
speculative extension.

</td>
<td width="50%" valign="top">

### Redesign

Reformulates the claim into a more specific, evidence-aware, risk-explicit, and
responsibly bounded statement.

</td>
</tr>
</table>

Together, these outputs position AI as a **productive adversary** rather than an
automatic scientific authority.

---

## Interpretation States

These three states describe the framework’s original research vocabulary.
In the current interface, the researcher records their assessment after
screening references and reviewing the evidence criteria.

| State | Meaning | Required interpretation |
|:---|:---|:---|
| **Grounded** | The claim shows comparatively stronger alignment with retrieved literature and makes relevant mechanisms and boundaries more explicit | Grounded does not mean experimentally validated |
| **Simulate** | The claim may support structured exploration but retains important assumptions or unresolved uncertainties | Further analysis and testing are required |
| **AI Blindspot** | Major evidentiary, mechanistic, contextual, manufacturing, or safety omissions may be hidden by fluent AI language | The claim requires substantial human interrogation |

These states support deliberation and prioritization. They are not scientific
verdicts or readiness classifications.

---

## Demonstration Cases

The app includes worked examples based on published lotus self-cleaning and
gecko adhesion studies, plus exercises on cactus-inspired fog collection and
an overgeneralized adhesion claim.

### Passive Fog Harvesting

Evaluation of water-harvesting concepts inspired by biological systems such as
the Namib Desert beetle and cactus spines.

**Primary analytical concerns**

- Surface morphology and wettability
- Droplet nucleation and directional transport
- Environmental and operational context
- Morphology-to-mechanism correspondence
- Fabrication, durability, and deployment constraints

The literature may support individual biological or physical principles without
validating the functional success of a complete engineered system.

### Extracellular-Vesicle-Inspired Nanomedicine

Evaluation of extracellular-vesicle-inspired systems proposed for targeted drug
delivery in inflammatory disease.

**Primary analytical concerns**

- Biological source and composition
- Targeting mechanism
- Cargo loading and release
- Biodistribution and immune interaction
- Toxicity and biological safety
- Manufacturing reproducibility
- Translational and regulatory constraints

Related literature does not independently establish clinical efficacy, clinical
safety, or therapeutic readiness.

### Additional Evaluation Claims

The framework can also be tested using claims involving:

- Synapse-inspired neuromorphic control for soft robotics
- Unicorn-horn-inspired spontaneous energy generation
- Shark-skin-inspired drag-reducing surfaces

These claims enable examination of mechanism gaps, unsupported extrapolation,
context transfer, manufacturability assumptions, and safety silence across
different domains.

---

## Evidence Interpretation

Titles and abstracts are screened for terms shared with the claim and the
selected lenses. These keywords help readers find passages to inspect. To
assess design validation, read the methods and results and check the same
mechanism, target function, scale, operating conditions and comparator.
Record what remains uncertain and what requires expert review.

The audit shows the outcome for each provider, distinguishing a completed
search with zero records from a source outage. Query syntax and metadata
coverage vary by provider. Crossref receives bibliographic keywords.

---

## Reproducible Evaluation

Use the full audit JSON to record the claim, pathway, translation inputs,
query for each provider, result limit, retrieval time, source status, references
and lens criteria. Include the references the researcher inspected and the
reasoning behind each assessment. Comparisons should report differences in
search settings and retrieval dates.

Run `python -m pytest -q` for the software regression suite. It exercises
source outages, recovery, deduplication and traceability using simulated
provider responses. Empirical validation requires reference cases and
independent human assessment.

---

## Research Design

EcoSentia is developed through a convergent three-strand research design:

1. **Bibliometric analysis**  
   Mapping research patterns at the intersection of artificial intelligence
   and biomimetics.

2. **Design-science artifact implementation**  
   Translating the governance framework into the EcoSentia Checkpoint.

3. **Expert formative evaluation**  
   Examining clarity, usefulness, critical-reasoning support, interpretability,
   usability, and educational potential.

Expert feedback supports iterative refinement of the artifact. It does not
constitute experimental, clinical, safety, or regulatory validation.

---

## Two-Layer Architecture

```mermaid
%%{init: {
  "theme": "base",
  "themeVariables": {
    "fontFamily": "Times New Roman, serif",
    "primaryTextColor": "#20242b",
    "lineColor": "#8f98a6"
  }
}}%%

flowchart TB
    G["Governance Layer<br/><b>EcoSentia Checkpoint</b><br/>Questions · Boundaries · Risks · Human Judgment"]
    X["Execution Layer<br/><b>Specialized Domain Tools</b><br/>Retrieval · Processing · Analysis · Visualization"]
    D["Accountable Human Decision"]

    X --> G
    G --> D

    style G fill:#e59aa5,stroke:#b66f7a,stroke-width:2px,color:#20242b
    style X fill:#ebb184,stroke:#be8053,stroke-width:2px,color:#20242b
    style D fill:#c2c9d4,stroke:#8f98a6,stroke-width:2px,color:#20242b
```

The execution layer retrieves and processes information. The governance layer
structures how outputs should be questioned, bounded, interpreted, and
documented.

Neither layer independently determines whether a claim is valid or ready for
implementation.

---

## Intended Users

EcoSentia is designed for:

- Biomimetic researchers
- Designers and engineers
- Computational biologists
- Interdisciplinary research teams
- Educators and students
- Scientific reviewers
- Developers of responsible AI tools

It is particularly relevant when AI-generated language appears more certain
than the available evidence permits.

---

## Appropriate Use

EcoSentia can support:

- Critical evaluation of AI-generated biomimetic claims
- Broad literature retrieval
- Identification of assumptions and evidence gaps
- Screening for characteristic translation risks
- Structured interdisciplinary discussion
- Refinement of early-stage claims
- Documentation of human-led reasoning
- Teaching and formative evaluation
- Comparison of claims under consistent settings

---

## Limitations and Prohibited Interpretation

EcoSentia must not be used to:

- Present speculative claims as validated findings
- Replace expert scientific review
- Infer validity from publication volume
- Treat a risk flag as proof that a claim is false
- Treat the absence of a flag as evidence of safety
- Present a Grounded state as experimental validation
- Claim prototype readiness without physical evaluation
- Claim clinical efficacy without appropriate clinical evidence
- Make autonomous clinical, safety, or regulatory decisions
- Advance high-stakes claims without relevant domain expertise

Rule-based screening may produce false positives or false negatives. Literature
retrieval may omit relevant studies or return indirectly related records.
Outputs therefore require inspection and expert interpretation.

---

## Local Installation

### Clone the repository

```bash
git clone https://github.com/Sogandste/EcoSentia.git
cd EcoSentia
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the environment

**macOS or Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### Install the dependencies

```bash
pip install -r requirements.txt
```

### Run the application

Start the API in one terminal and the Streamlit app in another, using the same
virtual environment.

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

```bash
python -m streamlit run app.py
```

For separate deployments, set `ECOSENTIA_API_URL` on the Streamlit host to the
deployed API base URL.

---

## Configuration and API Use

The Checkpoint accesses PubMed, Europe PMC, OpenAlex and Crossref. Optional API
settings include `ECOSENTIA_EMAIL`, `NCBI_API_KEY`, `OPENALEX_API_KEY` and
`ECOSENTIA_MAX_WORKERS`. Existing integrations can send `source: "Both"` for
PubMed and OpenAlex. The multi-lens endpoint accepts `sources` and `lenses`
lists to scope the audit.

Users should:

- Keep API keys outside the source code
- Use environment variables or secure platform secrets
- Never commit private credentials
- Document retrieval parameters used in reported analyses
- Consider API availability and indexing changes when interpreting results
- Review database usage policies and request limits

---

## Repository Structure

```text
EcoSentia/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── assets/
├── Bibliometric/
└── supporting-materials/
```

Repository contents may evolve as the software, analyses, documentation, and
reproducibility materials are refined.

---

## Research Status

[![Manuscript](https://img.shields.io/badge/Manuscript-Not%20Yet%20Published-e59aa5?style=flat-square)](#research-status)
[![Validation](https://img.shields.io/badge/Validation-Formative%20Research-ebb184?style=flat-square)](#research-status)
[![Development](https://img.shields.io/badge/Development-Active-c2c9d4?style=flat-square)](#research-status)

EcoSentia is an active research project. The associated manuscript has not yet
been published.

This repository should be interpreted as a research implementation rather than
a validated scientific, engineering, clinical, or regulatory system.

No physical prototype, wet-lab validation, animal validation, clinical
validation, or regulatory approval is claimed.

The interface, retrieval behavior, screening logic, documentation, and
supporting materials may change during continued development and evaluation.

---

## Citation

The associated manuscript has not yet been published. Formal citation metadata
will be added when a public manuscript record becomes available.

Until then, the project may be referenced as:

> **EcoSentia: A Human-Centric Governance Framework for Evidence-Aware
> AI-Assisted Biomimetic Design.**  
> Software repository: <https://github.com/Sogandste/EcoSentia>

Include the repository access date when required by the selected citation
style.

---

## Contributing

Contributions that improve transparency, reproducibility, usability,
accessibility, documentation, or testing are welcome.

Relevant contribution areas include:

- Evidence-query construction
- Retrieval reliability
- Risk-screening logic
- Domain-specific terminology
- Negative-control claims
- Interface accessibility
- Reproducibility documentation
- Test coverage
- Output and reporting functions

Changes affecting retrieval, support-level classification, or risk-screening
behavior should be documented explicitly.

---

## Responsible Use

Users remain responsible for:

- Inspecting the retrieved literature
- Evaluating study quality and relevance
- Consulting appropriate domain experts
- Documenting assumptions and uncertainties
- Conducting necessary experimental evaluation
- Assessing ethical and safety implications
- Following institutional and regulatory requirements

EcoSentia is intended to strengthen accountable inquiry, not automate
scientific authority.

---

## License

This project is distributed under the **MIT License**.

Use, modification, and redistribution are permitted under the conditions stated
in the [`LICENSE`](LICENSE) file.

The software is provided without warranty. Scientific, engineering, clinical,
ethical, safety, and regulatory interpretations remain the responsibility of
the user.

---

<div align="center">

### Core Proposition

**The central question is not whether AI can generate a biomimetic idea.**

**The central question is whether humans can identify what supports that idea,
what it assumes, where it may fail, and which decisions must remain under
accountable human judgment.**

<br>

[![EcoSentia](https://img.shields.io/badge/EcoSentia-Evidence--Aware%20Human%20Judgment-e59aa5?style=for-the-badge)](https://github.com/Sogandste/EcoSentia)

</div>

## Previous Checkpoint Walkthrough

These recordings show the version 0.5 interface. The current steps are in the [Checkpoint Workflow](#checkpoint-workflow).

### for more examination click [this link](https://huggingface.co/spaces/sogi23/EcoSentia) and do following steps mentioned below:

- according to [Checkpoint Workflow](#checkpoint-workflow) first you should select appropriate configuration for your problem:


![alt text](configuration-1.gif)



- then we go to step 1 (Refine Search Query), in this step you can choose to refine your query or leave it without any change:

![alt text](step1.gif)



- then in final step we run our evidence scan to see our related recors and then Generate prompts that you can select any of [these prompt](#structured-prompt-outputs)
and in final step you see your full multi-lens audit to give you more information for analysis. then you can get output in csv, json and html format(these are available formats now and it is possible to add other formats for output).


![alt text](step2-3-4.gif)