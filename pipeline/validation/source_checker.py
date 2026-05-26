"""Source manifest checking placeholders.

Maintain source inventory checks and source-aware reporting here.
"""


def load_source_manifest(path: str) -> dict:
    """Stub for future source manifest loading."""
    return {"sources": []}


def manifest_file_names(manifest: dict) -> set[str]:
    """Stub for future manifest file-name extraction."""
    return set()


def check_source_coverage(input_dir: str, manifest: dict) -> dict:
    """Stub for future input and manifest coverage checking."""
    return {
        "input_pdf_count": 0,
        "manifest_source_count": 0,
        "missing_from_input": [],
        "missing_from_manifest": [],
    }


def check_record_source(record: dict, manifest: dict) -> list[str]:
    """Stub for future record source checks."""
    return []
