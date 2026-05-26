# Local Setup

Keep this document updated as the team workflow changes.

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Prepare Data

1. Add research PDFs to `data/raw_pdfs/`.
2. Replace `data/source_manifest.yaml` example entries with the real source
   inventory.
3. Put the reviewed manual dataset in
   `data/manual_dataset/combined_dataset.json`.

## Run the CLI Scaffold

```bash
python -m pipeline.pipeline_runner --input data/raw_pdfs --manual-dataset data/manual_dataset/combined_dataset.json --run-name test_run --dry-run
```

This currently imports the runner stub and exits without processing data.

## Future Run Without LLM

```bash
python -m pipeline.pipeline_runner --input data/raw_pdfs --manual-dataset data/manual_dataset/combined_dataset.json --run-name test_run --no-llm
```

## Run Tests

```bash
pytest
```

## Docker

Build and run the pipeline scaffold:

```bash
docker compose run --rm pipeline
```

Run tests in Docker:

```bash
docker compose run --rm tests
```

The pipeline runner is currently a stub, so the Docker setup is mainly for a
consistent local environment until processing logic is implemented.
