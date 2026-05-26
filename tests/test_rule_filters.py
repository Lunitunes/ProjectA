from pipeline.filtering.rule_filters import classify_text, load_filter_config, score_text


def test_rule_filter_stubs_import():
    assert callable(load_filter_config)
    assert callable(score_text)
    assert callable(classify_text)
