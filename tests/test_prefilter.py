from src.prefilter import passes_prefilter


def test_accepts_mandi_climate_text():
    text = (
        "Mandi farmers in Bangladesh observe cloud formations and bird calls "
        "to predict when the monsoon rains will arrive in their region."
    )
    passes, failed = passes_prefilter(text)
    assert passes is True
    assert failed == []


def test_accepts_garo_soil_text():
    text = (
        "Garo elders assess soil by examining its colour and the presence of "
        "earthworms before choosing a site for jhum cultivation each season."
    )
    passes, failed = passes_prefilter(text)
    assert passes is True


def test_rejects_methodology_text():
    text = (
        "Questionnaires were administered to 120 households. "
        "Statistical analysis was conducted using SPSS version 24. "
        "P-values below 0.05 were considered statistically significant."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "methodology_only" in failed


def test_rejects_chakma_text():
    text = (
        "The Chakma community in the Chittagong Hill Tracts cultivates land "
        "using practices that differ significantly from those of other groups."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "other_community" in failed


def test_rejects_hajong_text():
    text = "The Hajong community practises jhum cultivation alongside other hill groups."
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "other_community" in failed


def test_rejects_literature_review():
    text = (
        "Literature review: Several studies have examined Indigenous knowledge systems. "
        "The theoretical framework draws on Berkes (1999) and Gadgil (2000)."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "literature_review_only" in failed


def test_rejects_text_without_community():
    text = (
        "Indigenous communities throughout Bangladesh have faced various challenges "
        "related to cultural preservation and representation over recent decades."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "not_mandi_specific" in failed


def test_rejects_text_with_community_but_no_domain():
    text = (
        "The Mandi people have rich cultural traditions, music, dance, and "
        "storytelling that are central to their community identity."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "not_climate_related" in failed


def test_rejects_political_land_rights():
    text = (
        "Mandi communities have long advocated for land tenure reform and political "
        "representation within national governance frameworks."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "political_without_climate_knowledge" in failed


def test_rejects_generic_bangladesh_content():
    text = (
        "Bangladesh experiences a tropical monsoon climate with heavy rainfall "
        "between June and September each year affecting all rural communities."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "not_mandi_specific" in failed


def test_multiple_failed_checks_reported():
    text = (
        "The Chakma community was studied using questionnaire-based methods "
        "and statistical analysis across three upazilas."
    )
    passes, failed = passes_prefilter(text)
    assert passes is False
    assert "other_community" in failed
    assert "methodology_only" in failed
