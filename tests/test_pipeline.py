# runs the whole pipeline on a tiny library that I can count by hand
import shutil
from datetime import date, timedelta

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
    config = yaml.safe_load((PROJECT / "config.yaml").read_text(encoding="utf-8"))
    for name, text in FILES.items():
        (tmp_path / "raw" / name).write_text(text, encoding="utf-8")
        config["sources"][name[:-4]]["rows_at_least"] = len(text.splitlines()) - 1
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
    # counted by hand: 4 loans, 2 late, 1 not back, 40p + £4.00 = £4.40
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


HEADER = FILES["loans.csv"].splitlines()[0]


def add_file(folder, name, header, rows):
    (folder / "raw" / name).write_text("\n".join([header, *rows]) + "\n", encoding="utf-8")


def ask(folder, sql):
    with duckdb.connect(str(folder / "warehouse/library.duckdb")) as con:
        return con.execute(sql).fetchall()


def test_next_month_the_newer_file_wins(small):
    run(small)
    add_file(small, "loans_2025_04.csv", HEADER, ["L3,M9,I1,B01,2025-03-05,2025-03-26,2025-04-01,120"])
    assert run(small) == 0
    first = exports(small)
    assert main(["--config", str(small / "config.yaml"), "--full-refresh"]) == 0
    assert exports(small) == first
    assert ask(small, "SELECT COUNT(*) FROM gold.outstanding_items") == [(0,)]


@pytest.mark.parametrize("problem", ["cut off", "no rows", "year 2062"])
def test_damaged_loans_file_stops_the_run(small, problem):
    lines = FILES["loans.csv"].splitlines()
    rows = {"cut off": lines[1:3], "no rows": [], "year 2062": lines[1:-1] + [lines[-1].replace("2025-03-15", "2062-03-15")]}
    add_file(small, "loans.csv", HEADER, rows[problem])
    assert run(small) == 1
    assert "Status: stopped" in (small / "reports/latest_run.md").read_text(encoding="utf-8")


def test_wrong_gold_table_is_not_kept(small):
    run(small)
    shutil.copytree(PROJECT / "sql/gold", small / "sql")
    (small / "sql/fact_loans.sql").write_text("SELECT * FROM silver.loans UNION ALL SELECT * FROM silver.loans")  # every loan twice
    config = (small / "config.yaml").read_text(encoding="utf-8")
    (small / "config.yaml").write_text(config.replace(str(PROJECT / "sql/gold"), str(small / "sql")), encoding="utf-8")
    assert run(small) == 1
    assert ask(small, "SELECT COUNT(*) FROM gold.fact_loans") == [(4,)]


def test_late_bands_change_on_the_right_day(small):
    due = date(2025, 1, 22)
    add_file(small, "loans_late.csv", HEADER, [f"D{days},M1,I1,B01,2025-01-01,{due},{due + timedelta(days=days)},{20 * days}" for days in (3, 4, 7, 8, 14, 15)])
    run(small)
    bands = ask(small, "SELECT days_late, days_late_band FROM gold.fact_loans WHERE loan_id LIKE 'D%' ORDER BY days_late")
    assert bands == [(3, "1-3 days"), (4, "4-7 days"), (7, "4-7 days"), (8, "8-14 days"), (14, "8-14 days"), (15, "15+ days")]


def test_member_bands_change_at_the_right_number(small):
    counts = (2, 3, 5, 6, 10, 11, 20, 21)
    add_file(small, "members_more.csv", FILES["members.csv"].splitlines()[0], [f"N{n},2020-01-01,18-34,Standard,B01," for n in counts])
    add_file(small, "loans_more.csv", HEADER, [f"N{n}-{i},N{n},I1,B01,2025-01-01,2025-01-22,2025-01-10," for n in counts for i in range(n)])
    run(small)
    bands = ask(small, "SELECT loans, loans_band FROM gold.member_activity WHERE member_id LIKE 'N%' ORDER BY loans")
    assert bands == [(2, "1-2"), (3, "3-5"), (5, "3-5"), (6, "6-10"), (10, "6-10"), (11, "11-20"), (20, "11-20"), (21, "21+")]


def test_next_step_for_loans_that_are_not_back(small):
    # I3 goes out twice and never comes back, so for the first loan the branch checks its own record
    add_file(small, "loans_open.csv", HEADER, ["L5,M1,I3,B01,2025-01-02,2025-01-23,,", "L6,M2,I3,B01,2025-02-01,2025-02-22,,"])
    run(small)
    steps = ask(small, "SELECT loan_id, next_step FROM gold.outstanding_items ORDER BY loan_id")
    assert steps == [("L3", "Nothing yet (not due)"), ("L5", "Check the record first"), ("L6", "Chase the member")]
