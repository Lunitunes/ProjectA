"""
Rule-based pre-filter.

Accepts a chunk only if it references the Mandi or Garo community AND
contains at least one climate/agriculture domain keyword, AND does not
match any hard-reject pattern.

Returns (passes: bool, failed_checks: list[str]).
failed_checks is empty when passes is True.
"""

COMMUNITY_KEYWORDS = {"mandi", "garo"}

DOMAIN_KEYWORDS = {
    "climate", "weather", "rain", "rainfall", "soil", "crop", "crops",
    "plant", "plants", "season", "seasonal", "flood", "drought", "farming",
    "farm", "agriculture", "agricultural", "land", "harvest", "sow",
    "cultivat", "monsoon", "water", "predict", "indicator", "observation",
    "adapt", "seed", "tree", "shrub", "environment", "temperature",
    "river", "stream", "moisture", "jhum", "shifting cultivation",
}

# pattern → failed_check label
_REJECT_PATTERNS: list[tuple[str, str]] = [
    # Other communities
    ("chakma",                   "other_community"),
    ("hajong",                   "other_community"),
    ("fisherfolk",               "other_community"),
    # Methodology
    ("questionnaire",            "methodology_only"),
    ("statistical analysis",     "methodology_only"),
    ("p-value",                  "methodology_only"),
    ("spss",                     "methodology_only"),
    ("regression",               "methodology_only"),
    ("chi-square",               "methodology_only"),
    ("sample size",              "methodology_only"),
    ("survey method",            "methodology_only"),
    ("methodology section",      "methodology_only"),
    # Literature / academic framework
    ("literature review",        "literature_review_only"),
    ("theoretical framework",    "literature_review_only"),
    # Political / land rights
    ("land rights",              "political_without_climate_knowledge"),
    ("land tenure",              "political_without_climate_knowledge"),
    ("political representation", "political_without_climate_knowledge"),
    ("human rights",             "political_without_climate_knowledge"),
    # Demographic / background statistics
    ("literacy rate",            "no_practical_decision_value"),
    ("household income",         "no_practical_decision_value"),
    ("per capita",               "no_practical_decision_value"),
    ("below poverty",            "no_practical_decision_value"),
    ("household size",           "no_practical_decision_value"),
    ("socioeconomic",            "no_practical_decision_value"),
    ("years of schooling",       "no_practical_decision_value"),
    ("educational level",        "no_practical_decision_value"),
    # Cultural / religious with no climate or agricultural decision value
    ("wedding cerem",            "unrelated_cultural_practice"),  # covers ceremony/ceremonies
    ("marriage cerem",           "unrelated_cultural_practice"),
    ("funeral rite",             "unrelated_cultural_practice"),
    ("burial ritual",            "unrelated_cultural_practice"),
]


def passes_prefilter(chunk_text: str) -> tuple[bool, list[str]]:
    """Return (passes, failed_checks). failed_checks is empty when passes=True."""
    normalized_text = chunk_text.lower()

    failed_checks: set[str] = set()
    for pattern, check in _REJECT_PATTERNS:
        if pattern in normalized_text:
            failed_checks.add(check)

    has_community_reference = any(keyword in normalized_text for keyword in COMMUNITY_KEYWORDS)
    has_climate_or_farming_signal = any(keyword in normalized_text for keyword in DOMAIN_KEYWORDS)

    if not has_community_reference:
        failed_checks.add("not_mandi_specific")
    if has_community_reference and not has_climate_or_farming_signal:
        failed_checks.add("not_climate_related")

    if failed_checks:
        return False, sorted(failed_checks)
    return True, []
