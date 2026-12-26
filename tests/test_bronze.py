# bronze: the same file loads only once, and the values stay as they came
from datetime import datetime

import duckdb
import pytest

from src import bronze

COLUMNS = ["branch_id", "branch_name"]
NOW = datetime(2026, 1, 1)


@pytest.fixture
def con():
    con = duckdb.connect()
    bronze.make_tables(con, {"branches": {"columns": COLUMNS}})
    return con


def test_same_file_loads_once(con, tmp_path):
    file = tmp_path / "branches.csv"
    file.write_text("branch_id,branch_name\nB01,Abbeygate\n")
    assert bronze.load_file(con, "branches", file, COLUMNS, NOW) == ("loaded", 1)
    copy = tmp_path / "branches_again.csv"
    copy.write_text(file.read_text())
    assert bronze.load_file(con, "branches", copy, COLUMNS, NOW) == ("skipped", 0)


def test_values_stay_as_they_came(con, tmp_path):
    file = tmp_path / "branches.csv"
    file.write_text("branch_id,branch_name\n b01,\n")
    bronze.load_file(con, "branches", file, COLUMNS, NOW)
    assert con.execute("SELECT branch_id, branch_name FROM bronze.branches").fetchall() == [(" b01", "")]


def test_wrong_columns_are_rejected(con, tmp_path):
    file = tmp_path / "branches.csv"
    file.write_text("code,branch_name\nB01,Abbeygate\n")
    with pytest.raises(bronze.WrongColumns):
        bronze.load_file(con, "branches", file, COLUMNS, NOW)
    assert con.execute("SELECT COUNT(*) FROM bronze.branches").fetchall() == [(0,)]
