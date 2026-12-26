# warn only reports, fail stops the run
import pytest

from src.checks import CheckFailed, Checks


def test_warn_only_reports():
    checks = Checks()
    checks.add("silver", "loans", "example", 3, "warn")
    assert checks.results[0][-1] == "WARN"


def test_fail_stops():
    with pytest.raises(CheckFailed):
        Checks().add("silver", "loans", "example", 1, "fail")
