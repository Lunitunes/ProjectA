from pipeline.reporting.coverage_checker import run_coverage_check
from pipeline.validation.source_checker import check_source_coverage


def test_coverage_checker_stubs_import():
    assert callable(run_coverage_check)
    assert callable(check_source_coverage)
