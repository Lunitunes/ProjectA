FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT ["python", "-m", "pipeline.pipeline_runner"]
CMD ["--input", "data/raw_pdfs", "--manual-dataset", "data/manual_dataset/combined_dataset.json", "--dry-run"]
