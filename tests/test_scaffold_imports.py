from pipeline.embeddings.embedding_index import load_manual_dataset
from pipeline.embeddings.embedding_screening import screen_candidate
from pipeline.extraction.corruption_detector import is_corrupted_text
from pipeline.extraction.pdf_extractor import extract_pdf_text
from pipeline.extraction.text_cleaner import clean_text
from pipeline.llm.llm_extractor import extract_records_from_text
from pipeline.outputs.output_router import route_records
from pipeline.outputs.review_exporter import export_human_review_sheet
from pipeline.pipeline_runner import main
from pipeline.reporting.report_generator import generate_run_report
from pipeline.reporting.run_logger import create_run_folder, write_log


def test_scaffold_functions_import():
    functions = [
        load_manual_dataset,
        screen_candidate,
        is_corrupted_text,
        extract_pdf_text,
        clean_text,
        extract_records_from_text,
        route_records,
        export_human_review_sheet,
        main,
        generate_run_report,
        create_run_folder,
        write_log,
    ]
    assert all(callable(function) for function in functions)
