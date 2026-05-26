"""Command-line runner placeholder.

Coordinate integration between extraction, filtering, embeddings, validation,
outputs, and reporting from this module when implementation begins.
"""

import argparse


def main(argv: list[str] | None = None) -> None:
    """Stub for the future command-line pipeline runner."""
    return None


def build_parser() -> argparse.ArgumentParser:
    """Stub for future CLI argument parsing."""
    return argparse.ArgumentParser(description="Mandi/Garo climate knowledge pipeline scaffold.")


def load_yaml(path: str) -> dict:
    """Stub for future YAML loading."""
    return {}


def process_pdfs(
    input_dir: str,
    run_dir: str,
    filter_config: dict,
    config: dict,
    manual_records: list[dict],
    llm_enabled: bool,
) -> list[dict]:
    """Stub for future PDF processing workflow."""
    return []


def split_into_chunks(text: str) -> list[str]:
    """Stub for future text chunking."""
    return []


def save_text(path: str, text: str) -> None:
    """Stub for future text output."""
    return None


def save_json(path: str, data: object) -> None:
    """Stub for future JSON output."""
    return None


if __name__ == "__main__":
    main()
