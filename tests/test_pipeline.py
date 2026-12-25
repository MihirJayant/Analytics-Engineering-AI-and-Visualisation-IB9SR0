import duckdb
import pytest
import yaml

from run_pipeline import main
from src.settings import PROJECT

FILES = {
    "branches.csv": "branch_id,branch_name,area,opened_year\nB01,Abbeygate,North,1962\nB02,Brookfield,North,1974\n",
    "items.csv": "item_id,title,item_type,category,replacement_cost,home_branch_id\nI1,River,Book,Fiction,£10.00,B01\nI2,Map,DVD,films,8.50,B02\nI3,Clock,Book,Childrens,5.00,B01\n",
    "members.csv": "member_id,join_date,age_band,membership_type,home_branch_id,postcode\nM1,2020-05-01,35 to 59,Standard,B01,zz1 2ab\nM1,01/05/2020,35 to 59,Standard,B01,ZZ12AB\nM2,10 Jun 2019,60+ ,Concession,B02,\n",
    "loans.csv": "loan_id,member_id,item_id,branch_id,loan_date,due_date,return_date,fine_pence\n"
                 "L1,M1,I1,B01,2025-01-01,2025-01-22,2025-01-24,40\n"
                 "L1,M1,I1,B01,2025-01-01,2025-01-22,2025-01-24,40\n"
                 "L2,M2,I2, b02,03/02/2025,10/02/2025,14/02/2025,-400\n"
                 "L3,M9,I1,B01,05 Mar 2025,26 Mar 2025,,\n"
                 "L4,M2,I2,B01,2025-03-10,2025-03-17,2025-03-15,\n",
}


@pytest.fixture
def small(tmp_path):
    (tmp_path / "raw").mkdir()
    for name, text in FILES.items():
        (tmp_path / "raw" / name).write_text(text, encoding="utf-8")
    config = yaml.safe_load((PROJECT / "config.yaml").read_text(encoding="utf-8"))
    config["paths"].update(raw="raw", sql=str(PROJECT / "sql" / "gold"))
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")
    return tmp_path


def run(folder):
    return main(["--config", str(folder / "config.yaml")])


def exports(folder):
    return {file.name: file.read_text() for file in (folder / "exports").glob("*.csv")}


def test_answers_match_my_own_counting(small):
    assert run(small) == 0
    con = duckdb.connect(str(small / "warehouse/library.duckdb"))
    totals = con.execute("SELECT SUM(loans), SUM(late_returns), SUM(not_returned), CAST(SUM(fines_gbp) AS DOUBLE) FROM gold.branch_monthly").fetchall()
    assert totals == [(4, 2, 1, 4.40)]
    assert con.execute("SELECT COUNT(*), SUM(is_never_borrowed) FROM gold.item_usage").fetchall() == [(3, 1)]


def test_second_run_changes_nothing(small):
    run(small)
    first = exports(small)
    assert run(small) == 0
    assert exports(small) == first


def test_bad_file_stops_the_run_and_gold_stays(small):
    run(small)
    first = exports(small)
    (small / "raw" / "loans_new.csv").write_text("loan_id,member_id\nL5,M1\n")
    assert run(small) == 1
    assert exports(small) == first
