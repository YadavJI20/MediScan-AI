import re


# Educational/offline screening rules. This is intentionally conservative:
# the database is not a substitute for a pharmacist, doctor, or authoritative
# drug-interaction service.
INTERACTION_RULES = [
    (("warfarin", "ibuprofen"), "increased bleeding risk", "high"),
    (("warfarin", "aspirin"), "increased bleeding risk", "high"),
    (("warfarin", "naproxen"), "increased bleeding risk", "high"),
    (("sildenafil", "nitroglycerin"), "potentially dangerous blood-pressure lowering", "high"),
    (("sildenafil", "isosorbide"), "potentially dangerous blood-pressure lowering", "high"),
    (("simvastatin", "clarithromycin"), "increased statin exposure and muscle-injury risk", "high"),
    (("atorvastatin", "clarithromycin"), "increased statin exposure and muscle-injury risk", "moderate"),
    (("metformin", "alcohol"), "may increase adverse effects; clinical context matters", "moderate"),
    (("ibuprofen", "aspirin"), "may increase gastrointestinal/bleeding risk", "moderate"),
    (("ibuprofen", "naproxen"), "duplicate NSAID therapy can increase adverse effects", "moderate"),
    (("sertraline", "tramadol"), "serotonergic adverse-effect risk", "high"),
    (("fluoxetine", "tramadol"), "serotonergic adverse-effect risk", "high"),
    (("lisinopril", "potassium"), "may increase potassium levels", "moderate"),
    (("spironolactone", "potassium"), "may increase potassium levels", "high"),
    (("methotrexate", "trimethoprim"), "can increase methotrexate toxicity", "high"),
    (("levothyroxine", "calcium"), "can reduce levothyroxine absorption when taken together", "moderate"),
    (("levothyroxine", "iron"), "can reduce levothyroxine absorption when taken together", "moderate"),
]

CATEGORY_RULES = [
    (("ibuprofen", "naproxen", "diclofenac", "aspirin"), "Multiple NSAID/anti-inflammatory medicines detected; duplicate therapy should be checked.", "moderate"),
]


def _norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def check_interactions(names):
    normalized = [_norm(x) for x in names if _norm(x)]
    findings = []

    for pair, effect, severity in INTERACTION_RULES:
        matched = []
        for medicine in pair:
            if any(re.search(r"\b" + re.escape(medicine) + r"\b", item) for item in normalized):
                matched.append(medicine)
        if len(matched) == len(pair):
            findings.append({
                "medicines": list(pair),
                "severity": severity,
                "effect": effect,
                "message": f"Potential interaction: {' + '.join(pair)} — {effect}.",
            })

    for group, message, severity in CATEGORY_RULES:
        matched = [medicine for medicine in group if any(
            re.search(r"\b" + re.escape(medicine) + r"\b", item) for item in normalized
        )]
        if len(matched) >= 2:
            findings.append({
                "medicines": matched,
                "severity": severity,
                "effect": "duplicate or overlapping therapy",
                "message": message,
            })

    # Remove duplicate findings while preserving order.
    unique = []
    seen = set()
    for item in findings:
        key = (tuple(item["medicines"]), item["message"])
        if key not in seen:
            seen.add(key)
            unique.append(item)

    return unique
