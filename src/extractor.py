"""
Mock LLM extractor.

In mock mode, assigns structured fields via keyword heuristics rather than
calling a real language model. Swap extract_entry() for a real LLM call in 
a later LLM-integration iteration.
"""

import re

KNOWLEDGE_TYPES = [
    "Traditional environmental observations",
    "Seasonal forecasting practices",
    "Agricultural adaptation strategies",
    "Local indicators of climate variability",
]

CATEGORIES = [
    "Rain Prediction",
    "Soil Assessment",
    "Crop Timing",
    "Flood Response",
    "Drought Response",
    "Plant Use",
    "Seasonal Observation",
    "Farming Adaptation",
]

_CATEGORY_SIGNALS: list[tuple[str, list[str]]] = [
    ("Flood Response",      ["flood", "inundat", "waterlog", "submerge"]),
    ("Drought Response",    ["drought", "dry season", "water scarc", "lack of rain"]),
    ("Rain Prediction",     ["rain", "rainfall", "predict rain", "cloud", "thunder"]),
    ("Crop Timing",         ["sow", "planting schedule", "when to plant", "harvest time"]),
    ("Plant Use",           ["medicinal", "herb", "tree species", "shrub", "plant use"]),
    ("Farming Adaptation",  ["adapt", "new practice", "cope with", "change practice"]),
    ("Soil Assessment",     ["soil", "earthworm", "clay", "loam", "sandy soil", "fertile"]),
    ("Seasonal Observation",["season", "monsoon", "annual", "flowering", "cultivat", "seed"]),
]

_TYPE_SIGNALS: list[tuple[str, list[str]]] = [
    ("Seasonal forecasting practices",          ["forecast", "predict", "sign of rain", "early indicator"]),
    ("Agricultural adaptation strategies",      ["adapt", "shift crop", "new variety", "cope with"]),
    ("Local indicators of climate variability", ["indicator", "signal", "sign", "notice", "observe change"]),
]

# Explicit observe/indicator signals
_OBSERVE_SIGNALS = [
    "observe", "observ", "noticed", "respond", "when they see", "when it",
    "indicator", "sign", "signal",
]

# Environmental condition signals — a chunk mentioning one of these has a natural trigger
_ENV_TRIGGER_SIGNALS = [
    "rainfall", "rain", "flood", "drought", "soil", "season", "monsoon",
    "weather", "temperature", "moisture", "river level", "cloud", "wind",
]

# Action signals — indicates a practical farming/land-use response
_ACTION_SIGNALS = [
    "plant", "sow", "harvest", "cultivat", "adapt", "prepare",
    "store seed", "store crop", "move crop", "shift crop",
    "apply", "decide", "choose", "select field", "practice",
]

_KEYWORD_POOL = [
    "rainfall", "rain", "monsoon", "flood", "drought", "soil", "crop", "crops",
    "season", "seasonal", "plant", "plants", "farming", "harvest", "seed", "seeds",
    "elder", "traditional", "agriculture", "water", "jhum", "cultivation",
    "prediction", "indicator", "adaptation", "climate", "weather", "environment",
    "land", "forest", "tree", "shrub", "earthworm", "moisture", "river",
]


def _pick(text: str, signals: list[tuple[str, list[str]]], default: str) -> str:
    lower = text.lower()
    for label, keywords in signals:
        for k in keywords:
            if re.search(r'\b' + re.escape(k), lower):
                return label
    return default


def _confidence_level(text: str) -> str:
    lower = text.lower()
    high_signals = ["always", "every year", "traditionally", "generations", "consistently"]
    med_signals  = ["usually", "often", "generally", "tend to", "most years"]
    if any(k in lower for k in high_signals):
        return "High — consistent with traditional practice reported across generations"
    if any(k in lower for k in med_signals):
        return "Medium — stated as common practice without explicit frequency"
    return "Low — single mention without corroboration"


def _observe_and_respond(text: str) -> bool:
    """
    Return True if the text describes an observe-and-respond pattern.
    Detects explicit observe signals, or the combination of an environmental
    trigger with a practical farming/land-use action.
    """
    lower = text.lower()
    if any(k in lower for k in _OBSERVE_SIGNALS):
        return True
    has_trigger = any(k in lower for k in _ENV_TRIGGER_SIGNALS)
    has_action  = any(k in lower for k in _ACTION_SIGNALS)
    return has_trigger and has_action


def _extract_keywords(text: str) -> list[str]:
    lower = text.lower()
    found = [k for k in _KEYWORD_POOL if re.search(r'\b' + re.escape(k), lower)][:6]
    while len(found) < 4:
        found.append("indigenous knowledge")
    return found


def entry_id(n: int) -> str:
    return f"MK-CL-{n:03d}"


def extract_entry(chunk: dict, source_file: str, entry_number: int) -> dict:
    """Return a structured knowledge entry dict (mock mode)."""
    text = chunk["text"]

    category       = _pick(text, _CATEGORY_SIGNALS, "Seasonal Observation")
    knowledge_type = _pick(text, _TYPE_SIGNALS, "Traditional environmental observations")
    confidence     = _confidence_level(text)
    keywords       = _extract_keywords(text)

    if _observe_and_respond(text):
        context_of_use = "When observing environmental or seasonal conditions"
        action_taken   = ["Apply knowledge to farming or land-use decision"]
        exceptions     = ["May vary by specific location or year"]
    else:
        context_of_use = "not_applicable"
        action_taken   = "not_applicable"
        exceptions     = "not_applicable"

    return {
        "id":                    entry_id(entry_number),
        "raw_text":              text,
        "standardized_statement": text,
        "location":              "not documented in source",
        "knowledge_type":        knowledge_type,
        "category":              category,
        "context_of_use":        context_of_use,
        "action_taken":          action_taken,
        "exceptions":            exceptions,
        "confidence_level":      confidence,
        "cultural_notes":        "Cultural transmission not documented in source.",
        "source": {
            "citation": source_file,
            "page":     chunk.get("page", "page not available"),
            "location": "not documented in source",
        },
        "keywords": keywords,
    }
