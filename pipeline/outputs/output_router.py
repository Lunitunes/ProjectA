"""Output routing placeholder.

Implement valid, flagged, and rejected output handling here later.

The scaffold keeps this module importable, but it does not currently write
output files or make acceptance decisions.
"""


def route_records(records: list[dict], output_root: str, min_raw_text_length: int = 40) -> dict:
    """Placeholder for future output routing.

    Later this should save records into valid, flagged, and rejected groups and
    produce a human review sheet. For now, it returns empty groups so the rest
    of the pipeline can run without output handling.
    """
    return {"valid": [], "flagged": [], "rejected": []}
