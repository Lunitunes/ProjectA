from src.validator import validate_entry

VALID_ENTRY = {
    "id":                     "MK-CL-001",
    "raw_text":               "Mandi farmers observe soil colour before selecting a planting site.",
    "standardized_statement": "Mandi farmers observe soil colour before selecting a planting site.",
    "location":               "not documented in source",
    "knowledge_type":         "Traditional environmental observations",
    "category":               "Soil Assessment",
    "context_of_use":         "not_applicable",
    "action_taken":           "not_applicable",
    "exceptions":             "not_applicable",
    "confidence_level":       "High — consistent with traditional practice reported across generations",
    "cultural_notes":         "Cultural transmission not documented in source.",
    "source": {
        "citation": "sample.txt",
        "page":     "page not available",
        "location": "not documented in source",
    },
    "keywords": ["soil", "farming", "traditional", "observation"],
}


def test_valid_entry_has_no_errors():
    assert validate_entry(VALID_ENTRY) == []


def test_missing_field_raises_error():
    entry = {k: v for k, v in VALID_ENTRY.items() if k != "category"}
    errors = validate_entry(entry)
    assert any(e["field"] == "category" for e in errors)


def test_invalid_knowledge_type():
    entry = {**VALID_ENTRY, "knowledge_type": "Made Up Type"}
    errors = validate_entry(entry)
    assert any(e["field"] == "knowledge_type" for e in errors)


def test_invalid_category():
    entry = {**VALID_ENTRY, "category": "Not A Category"}
    errors = validate_entry(entry)
    assert any(e["field"] == "category" for e in errors)


def test_confidence_level_must_include_reason():
    entry = {**VALID_ENTRY, "confidence_level": "High"}
    errors = validate_entry(entry)
    assert any(e["field"] == "confidence_level" for e in errors)


def test_confidence_level_valid_formats():
    for level in ("High", "Medium", "Low"):
        entry = {**VALID_ENTRY, "confidence_level": f"{level} — some reason here"}
        assert validate_entry(entry) == [], f"Should accept: {level}"


def test_empty_standardized_statement_is_invalid():
    entry = {**VALID_ENTRY, "standardized_statement": "   "}
    errors = validate_entry(entry)
    assert any(e["field"] == "standardized_statement" for e in errors)


def test_source_must_be_dict():
    entry = {**VALID_ENTRY, "source": "some string"}
    errors = validate_entry(entry)
    assert any(e["field"] == "source" for e in errors)


def test_source_missing_subfield():
    entry = {**VALID_ENTRY, "source": {"citation": "x", "page": "y"}}
    errors = validate_entry(entry)
    assert any("source.location" in e["field"] for e in errors)


def test_keywords_must_have_4_to_6_items():
    entry = {**VALID_ENTRY, "keywords": ["soil", "farm"]}
    errors = validate_entry(entry)
    assert any(e["field"] == "keywords" for e in errors)


def test_keywords_7_items_is_invalid():
    entry = {**VALID_ENTRY, "keywords": ["a", "b", "c", "d", "e", "f", "g"]}
    errors = validate_entry(entry)
    assert any(e["field"] == "keywords" for e in errors)


def test_keywords_4_items_is_valid():
    entry = {**VALID_ENTRY, "keywords": ["soil", "farm", "season", "crop"]}
    assert validate_entry(entry) == []


def test_all_valid_knowledge_types_accepted():
    types = [
        "Traditional environmental observations",
        "Seasonal forecasting practices",
        "Agricultural adaptation strategies",
        "Local indicators of climate variability",
    ]
    for kt in types:
        entry = {**VALID_ENTRY, "knowledge_type": kt}
        assert validate_entry(entry) == [], f"Should accept: {kt}"


def test_all_valid_categories_accepted():
    cats = [
        "Rain Prediction", "Soil Assessment", "Crop Timing", "Flood Response",
        "Drought Response", "Plant Use", "Seasonal Observation", "Farming Adaptation",
    ]
    for cat in cats:
        entry = {**VALID_ENTRY, "category": cat}
        assert validate_entry(entry) == [], f"Should accept: {cat}"
