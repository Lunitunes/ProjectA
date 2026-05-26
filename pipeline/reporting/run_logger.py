"""Run logging placeholder.

Implement run folder creation and traceable logs here later.
"""

from pathlib import Path

DEFAULT_RUN_FOLDERS = [
    "extracted_text",
    "chunks",
    "filtered",
    "embedded_screening",
    "llm_candidates",
    "valid",
    "flagged",
    "rejected",
    "logs",
    "reports",
]


def create_run_folder(base_dir: str, run_name: str | None, folder_names: list[str] | None = None) -> Path:
    """Stub for future run folder creation."""
    return Path(base_dir) / (run_name or "stub_run")


def write_log(run_dir: str, message: str) -> None:
    """Stub for future run logging."""
    return None
