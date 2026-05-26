from pipeline.validation import schema_validator


def test_schema_validator_stub_imports():
    assert callable(schema_validator.validate_record)
    assert callable(schema_validator.duplicate_keywords)
    assert "raw_text" in schema_validator.REQUIRED_FIELDS
