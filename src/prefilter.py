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
    ("chakma",                   "other_community"),
    ("hajong",                   "other_community"),
    ("fisherfolk",               "other_community"),
    ("questionnaire",            "methodology_only"),
    ("statistical analysis",     "methodology_only"),
    ("p-value",                  "methodology_only"),
    ("spss",                     "methodology_only"),
    ("regression",               "methodology_only"),
    ("chi-square",               "methodology_only"),
    ("sample size",              "methodology_only"),
    ("survey method",            "methodology_only"),
    ("methodology section",      "methodology_only"),
    ("literature review",        "literature_review_only"),
    ("theoretical framework",    "literature_review_only"),
    ("land rights",              "political_without_climate_knowledge"),
    ("land tenure",              "political_without_climate_knowledge"),
    ("political representation", "political_without_climate_knowledge"),
    ("human rights",             "political_without_climate_knowledge"),
]


def passes_prefilter(chunk_text: str) -> tuple[bool, list[str]]:
    """Return (passes, failed_checks). failed_checks is empty when passes=True."""
    lower = chunk_text.lower()

    failed: set[str] = set()
    for pattern, check in _REJECT_PATTERNS:
        if pattern in lower:
            failed.add(check)

    has_community = any(kw in lower for kw in COMMUNITY_KEYWORDS)
    has_domain    = any(kw in lower for kw in DOMAIN_KEYWORDS)

    if not has_community:
        failed.add("not_mandi_specific")
    if has_community and not has_domain:
        failed.add("not_climate_related")

    if failed:
        return False, sorted(failed)
    return True, []
