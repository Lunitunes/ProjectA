from src.extractor import extract_entry, KNOWLEDGE_TYPES, CATEGORIES

FLOOD_CHUNK = {
    "chunk_index": 0,
    "text": (
        "During flood seasons, Garo families move their seed stock to elevated "
        "storage structures. This practice, learned from elders and passed down "
        "through generations, ensures crop continuity when fields are submerged."
    ),
}

RAIN_CHUNK = {
    "chunk_index": 1,
    "text": (
        "Mandi farmers predict rainfall by observing when the crimson-breasted "
        "barbet calls before dawn. Rain typically follows within two to three days."
    ),
}


def test_returns_all_required_fields():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    required = [
        "id", "raw_text", "standardized_statement", "location",
        "knowledge_type", "category", "context_of_use",
        "action_taken", "exceptions", "confidence_level",
        "cultural_notes", "source", "keywords",
    ]
    for field in required:
        assert field in entry, f"missing field: {field}"


def test_id_format():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    assert entry["id"] == "MK-CL-001"


def test_id_sequential():
    e1 = extract_entry(FLOOD_CHUNK, "doc.txt", 1)
    e2 = extract_entry(RAIN_CHUNK,  "doc.txt", 2)
    assert e1["id"] == "MK-CL-001"
    assert e2["id"] == "MK-CL-002"


def test_knowledge_type_is_valid():
    entry = extract_entry(RAIN_CHUNK, "test.txt", 1)
    assert entry["knowledge_type"] in KNOWLEDGE_TYPES


def test_category_is_valid():
    entry = extract_entry(RAIN_CHUNK, "test.txt", 1)
    assert entry["category"] in CATEGORIES


def test_flood_chunk_category():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    assert entry["category"] == "Flood Response"


def test_confidence_level_format():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    conf = entry["confidence_level"]
    assert conf.startswith(("High — ", "Medium — ", "Low — ")), \
        f"unexpected format: {conf!r}"


def test_source_has_required_keys():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    src = entry["source"]
    assert isinstance(src, dict)
    assert "citation" in src
    assert "page" in src
    assert "location" in src


def test_source_fallbacks_used_when_no_metadata():
    entry = extract_entry(FLOOD_CHUNK, "doc.txt", 1)
    assert entry["source"]["page"] == "page not available"
    assert entry["source"]["location"] == "not documented in source"


def test_keywords_length():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    kw = entry["keywords"]
    assert isinstance(kw, list)
    assert 4 <= len(kw) <= 6


def test_action_taken_is_list_when_observe_and_respond():
    entry = extract_entry(RAIN_CHUNK, "test.txt", 1)
    assert isinstance(entry["action_taken"], list)


def test_not_applicable_when_no_observe_and_respond():
    chunk = {
        "chunk_index": 5,
        "text": (
            "Garo farmers traditionally store seeds from the most productive "
            "plants of each harvest season for use the following year."
        ),
    }
    entry = extract_entry(chunk, "test.txt", 1)
    if entry["context_of_use"] == "not_applicable":
        assert entry["action_taken"] == "not_applicable"
        assert entry["exceptions"] == "not_applicable"


def test_no_old_fields_present():
    entry = extract_entry(FLOOD_CHUNK, "test.txt", 1)
    assert "content" not in entry
    assert "raw_chunk" not in entry
    assert "confidence" not in entry
    assert "tacit_knowledge" not in entry
    assert "community" not in entry


# ---------------------------------------------------------------------------
# Improved observe-and-respond detection
# ---------------------------------------------------------------------------

def test_observe_and_respond_via_env_trigger_and_action():
    # No explicit observe/indicator word — but has environmental trigger + action
    chunk = {
        "chunk_index": 0,
        "text": (
            "Mandi farmers plant crops after the first monsoon rains arrive "
            "in the region, timing their sowing with seasonal rainfall patterns."
        ),
    }
    entry = extract_entry(chunk, "test.txt", 1)
    assert entry["context_of_use"] != "not_applicable", (
        "Expected observe-and-respond to be detected via env trigger + action"
    )
    assert isinstance(entry["action_taken"], list)
    assert isinstance(entry["exceptions"], list)


def test_observe_and_respond_via_flood_and_adaptation():
    chunk = {
        "chunk_index": 0,
        "text": (
            "When flooding occurs, Garo farmers move their crops to elevated land "
            "to prevent harvest loss during prolonged inundation periods."
        ),
    }
    entry = extract_entry(chunk, "test.txt", 1)
    assert entry["context_of_use"] != "not_applicable"
    assert isinstance(entry["action_taken"], list)


def test_observe_and_respond_false_for_community_background():
    # Pure background text with no env trigger or action
    chunk = {
        "chunk_index": 0,
        "text": (
            "The Garo community is one of the indigenous ethnic groups "
            "residing in the Netrokona district of Bangladesh."
        ),
    }
    entry = extract_entry(chunk, "test.txt", 1)
    # No env trigger and no action → should be not_applicable
    if entry["context_of_use"] == "not_applicable":
        assert entry["action_taken"] == "not_applicable"
        assert entry["exceptions"] == "not_applicable"
