from pipeline.validation.deduplicator import find_duplicate_ids


def test_deduplicator_stub_imports():
    assert callable(find_duplicate_ids)
