from typing import Dict

DEFAULT_CLAIMS: Dict[str, str] = {
    "Fog": (
        "A surface structure inspired by the Namib desert beetle "
        "for passive water collection and harvesting."
    ),
    "EV": (
        "An extracellular vesicle-inspired nanoparticle for targeted "
        "drug delivery in inflammatory disease."
    ),
    "Custom": "",
}


WORKED_EXAMPLES = {
    "Lotus leaf · self-cleaning surface": {
        "claim": "A lotus-inspired textured surface can remove particulate contamination as water droplets roll off.",
        "biological_model": "lotus leaf, Nelumbo nucifera",
        "target_function": "self-cleaning, particle removal",
        "application_context": "Exterior surface exposed to rain and dust",
        "mechanism_keywords": "surface roughness, water repellency",
        "preset": "custom",
        "citation": ("Barthlott & Neinhuis (1997), Purity of the sacred lotus", "10.1007/s004250050096"),
        "interpretation": "The study links surface properties and particle removal in the biological system. "
                          "For the design claim, check particle removal against a smooth control, and look for "
                          "separate durability data under outdoor wear.",
    },
    "Gecko · reversible dry adhesion": {
        "claim": "A gecko-inspired dry adhesive can be detached and reused on smooth panels.",
        "biological_model": "gecko setae, gecko adhesion",
        "target_function": "dry adhesion, reversible adhesion",
        "application_context": "Repeated attachment to smooth dry panels",
        "mechanism_keywords": "setae, contact forces",
        "preset": "custom",
        "citation": ("Autumn et al. (2000), Adhesive force of a single gecko foot-hair", "10.1038/35015073"),
        "interpretation": "Force measured for a single seta is evidence about the biological mechanism at that scale. "
                          "A reusable panel adhesive needs separate data on contact area, load and repeated cycles.",
    },
    "Cactus spines · fog collection hypothesis": {
        "claim": "A cactus-spine-inspired surface could move collected fog droplets toward a reservoir at low wind speeds.",
        "biological_model": "cactus spines",
        "target_function": "fog collection, droplet transport",
        "application_context": "Low-wind outdoor operation",
        "mechanism_keywords": "droplet transport, conical surface",
        "preset": "custom",
        "citation": ("Ju et al. (2012), Fog collection in cactus", "10.1038/ncomms2253"),
        "interpretation": "Record what a prototype would need to show against a flat control. Separate directional "
                          "droplet transport from net water collection under realistic conditions.",
    },
    "Classroom stress test · universal gecko adhesion": {
        "claim": "A gecko-inspired pad will adhere to every wet or dry surface at every scale.",
        "biological_model": "gecko adhesion",
        "target_function": "reversible adhesion",
        "application_context": "Mixed substrates and moisture conditions",
        "mechanism_keywords": "contact forces",
        "preset": "custom",
        "interpretation": "Look for one substrate or condition where the claim fails and specify the test conditions. "
                          "A relevant paper about dry adhesion can still leave wet adhesion and scaling open.",
    },
}
