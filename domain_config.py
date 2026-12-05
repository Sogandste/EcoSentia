# domain_config.py
"""
Centralized domain configuration.
All domain-specific terms, lenses, and checklist items live here.
"""

from typing import Dict, List, FrozenSet

FOG_ANCHORS: Dict[str, List[str]] = {
    "bio_model": [
        "Namib desert beetle", "desert beetle", "Stenocara",
    ],
    "function": [
        "fog harvesting", "water harvesting", "water collection",
        "dew collection", "atmospheric water harvesting",
    ],
    "mechanism": [
        "wettability", "hydrophilic", "hydrophobic",
        "wettability gradient", "condensation",
        "droplet transport", "droplet nucleation", "droplet coalescence",
    ],
    "design": [
        "biomimetic", "bioinspired", "coating",
        "microstructure", "patterned surface", "textured surface",
    ],
    "negative": [
        "mast cell", "interferon", "IFN", "antiviral", "vaccinal",
        "monoclonal antibody", "ferroptosis", "lung disease",
        "cloud removal", "remote sensing", "image restoration",
        "immunity", "immune", "cortical actin",
    ],
}

EV_ANCHORS: Dict[str, List[str]] = {
    "bio_model": [
        "extracellular vesicle", "exosome", "cell-derived vesicle",
    ],
    "function": [
        "drug delivery", "targeted delivery", "immune modulation", "cargo delivery",
    ],
    "mechanism": [
        "cellular uptake", "membrane fusion", "targeting",
        "biodistribution", "immune evasion", "biocompatibility",
    ],
    "design": [
        "biomimetic", "bioinspired", "nanomedicine", "nanoparticle",
        "vesicle-inspired", "membrane-coated nanoparticle",
    ],
    "negative": [
        "cloud removal", "fog harvesting", "water collection",
        "anti-fog coating", "surface wettability for condensation", "remote sensing",
    ],
}

KNOWN_PHRASES: FrozenSet[str] = frozenset([
    "fog harvesting", "water harvesting", "water collection",
    "namib desert beetle", "extracellular vesicle", "drug delivery",
    "surface wettability", "wettability gradient", "droplet transport",
    "bioinspired surface", "biomimetic coating", "reversible adhesion",
    "wet biomedical", "drag reduction", "anti-fouling", "self-cleaning",
    "shark skin", "lotus effect", "gecko adhesion", "mussel adhesive",
    "membrane-coated", "targeted delivery", "immune evasion",
    "nanoparticle", "cellular uptake", "membrane fusion",
])

def get_anchors(preset: str) -> Dict[str, List[str]]:
    p = (preset or "").strip().lower()
    if p == "fog":
        return FOG_ANCHORS
    if p == "ev":
        return EV_ANCHORS
    return {"bio_model": [], "function": [], "mechanism": [], "design": [], "negative": []}


def get_positive_terms(preset: str) -> List[str]:
    a = get_anchors(preset)
    return a["bio_model"] + a["function"] + a["mechanism"] + a["design"]


def get_negative_terms(preset: str) -> List[str]:
    return get_anchors(preset).get("negative", [])

SOURCES = ("PubMed", "Europe PMC", "OpenAlex", "Crossref")
LEGACY_BOTH = ("PubMed", "OpenAlex")
SUPPORT_BASIS = "lexical-retrieval"
VALIDATION_STATUS = "Not assessed by EcoSentia"

# The short criteria appear before a scan and follow each claim into the report.
LENSES = {
    "mechanism": (
        "Mechanism",
        "How does the proposed mechanism produce the result?",
        "A controlled comparison isolates the proposed causal feature and measures the target function.",
        "The design looks like the biological form, or a paper proposes a mechanism without testing it.",
        "Compare an otherwise equivalent design with and without the claimed feature. Record the outcome and a rival explanation.",
        "Biological accuracy checks the source organism. This lens tests the proposed causal link.",
        ["mechanism", "wettability", "causal", "control", "biophysical", "adhesion", "force"],
    ),
    "context": (
        "Context",
        "Under what conditions would the biological trait work in this design?",
        "The study reports conditions for both the organism and the design. It measures performance across the intended operating range.",
        "The result comes from a different environment. The study leaves the design’s operating conditions untested.",
        "Pick the condition that matters most. Compare the ranges for the organism, the study, and the proposed design.",
        "Scale examines dimensions and regimes. Context examines the operating environment.",
        ["environment", "operating conditions", "humidity", "temperature", "flow", "substrate"],
    ),
    "scale": (
        "Scale",
        "Does the function persist at the proposed size or throughput?",
        "The study reports feature sizes and tests them at the intended scale, or explains why its scaling model applies.",
        "The study uses a small prototype and assumes the result holds at another size or throughput.",
        "Record feature sizes in the biological system, study and target design. Identify a size or throughput at which the mechanism could fail.",
        "Manufacturability checks production repeatability. This lens checks performance as dimensions change.",
        ["scale", "scaling", "feature size", "dimension", "microstructure", "throughput"],
    ),
    "manufacturability": (
        "Manufacturability",
        "Can the functional feature be made repeatedly with the proposed materials and tolerances?",
        "Repeat production runs show which tolerances are met, which materials work, how many parts pass, and how they perform.",
        "A one-off specimen is presented without yield, tolerance or repeatability data.",
        "Identify the tightest functional tolerance. Check how it was measured across samples and whether the proposed process can reproduce it.",
        "Compare fabrication yield and durability with the environmental footprint of the process.",
        ["fabrication", "manufacturing", "tolerance", "yield", "coating", "lithography", "production"],
    ),
    "safety": (
        "Safety",
        "What harms could arise under realistic exposure and failure conditions?",
        "Qualified reviewers assess hazards using exposure measurements, adverse outcomes, and relevant standards.",
        "A lack of reported harm or a generic material claim is treated as evidence of safety.",
        "List the exposure routes and plausible failure modes. Ask the appropriate specialist to verify the endpoints, exposure conditions and standards.",
        "Sustainability covers life-cycle impacts. Ethics and social impact covers who bears those risks.",
        ["safety", "toxicity", "biocompatibility", "exposure", "hazard", "degradation", "adverse"],
    ),
    "biological_accuracy": (
        "Biological accuracy",
        "Is the organism, trait and biological function described accurately?",
        "A primary study identifies the organism and measures the trait or function in a described setting.",
        "A secondary account generalizes across species or assumes an adaptive function from appearance.",
        "Verify the species and trait against a primary source. Compare its observations with the claim and note any competing explanation.",
        "Confirm the source biology here. Use Mechanism to examine the design’s causal claim.",
        ["species", "organism", "trait", "morphology", "behavior", "ecology", "adaptation"],
    ),
    "evidence_quality": (
        "Evidence quality and uncertainty",
        "Which studies can you rely on for this claim? What’s still uncertain?",
        "The studies address the claim under relevant conditions and report their methods, comparisons, and uncertainty. The review considers independent evidence.",
        "The conclusion relies on title matches, missing methods, different conditions, or several papers that cite the same experiment.",
        "Read the methods and results of one primary study. Record the comparator, sample size, uncertainty, limitations and any conflicting result.",
        "Use these checks for every lens before you record your assessment.",
        ["control", "replication", "uncertainty", "validation", "sample size", "systematic review", "benchmark"],
    ),
    "sustainability": (
        "Environmental sustainability",
        "How does the design compare with a baseline over its life cycle?",
        "The study compares the same functional unit and accounts for materials, energy, manufacturing, service life, and end of life.",
        "The claim rests on inspiration from nature or on lower energy use during operation alone.",
        "Specify a functional unit and baseline. Compare material, energy, service life and disposal, and record any burden shifted to another stage.",
        "A more durable or easier-to-make option can increase material or energy demands.",
        ["life cycle", "lifecycle", "environmental impact", "energy", "recycling", "emissions", "durability"],
    ),
    "ethics_social": (
        "Ethics and social impact",
        "Who benefits, who bears the burden and whose input is needed?",
        "The review names the affected groups and trade-offs. It records who was consulted, who has access, and who is accountable.",
        "The claim describes an overall benefit and leaves out who has access or bears the risks and costs.",
        "Identify one group that may bear costs or risks. Record whose input is needed and what decision their input could change.",
        "Safety addresses exposure and hazards. This lens examines consent, access and the distribution of impacts.",
        ["ethics", "equity", "stakeholder", "community", "access", "consent", "justice"],
    ),
}

ALL_LENSES = list(LENSES)
LENS_TERMS = {key: items[-1] for key, items in LENSES.items()}
LENS_CHECKLIST = {key: [items[2], items[4]] for key, items in LENSES.items()}
EXPERT_VERIFICATION_REQUIRED = frozenset({"safety"})

# Legacy API levels are aliases for text matching, retained for older clients.
SUPPORT_LEVEL_DEFINITIONS = {
    "direct": "Several retrieved records share the claim’s vocabulary.",
    "moderate": "At least one retrieved record shares the claim’s vocabulary closely.",
    "indirect": "Retrieved records share some claim terms.",
    "limited": "Retrieved records share few or no distinctive claim terms.",
    "none": "No records are available for text screening. Check source status.",
}


def get_support_definition(level: str) -> str:
    return SUPPORT_LEVEL_DEFINITIONS.get((level or "none").strip().lower(), "")


def get_lens_checklist(lens: str) -> List[str]:
    return LENS_CHECKLIST.get(lens, [])


def get_lens_question(lens: str) -> str:
    return LENSES[lens][1] if lens in LENSES else ""


def requires_expert_verification(lens: str) -> bool:
    return lens in EXPERT_VERIFICATION_REQUIRED
