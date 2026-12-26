# many spellings become one label, and copies are removed
import pandas as pd

from src.cleaning import clean_id, clean_label, newest_rows

LABELS = {"fiction": "Fiction", "childrens": "Children"}


def test_ids_become_one_spelling():
    assert clean_id(pd.Series([" b02", "B02", "b02 "])).tolist() == ["B02", "B02", "B02"]


def test_new_label_becomes_unknown():
    assert clean_label(pd.Series(["FICTION ", "Childrens", "Comics"]), LABELS).tolist() == ["Fiction", "Children", "Unknown"]


def test_exact_copy_is_removed_and_newest_load_wins():
    rows = pd.DataFrame({
        "loan_id": ["L1", "L1", "L2", "L2"],
        "return_date": ["", "", "", "2026-01-20"],
        "_loaded_at": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-01", "2026-02-01"]),
    })
    assert newest_rows(rows, "loan_id").values.tolist() == [["L1", ""], ["L2", "2026-01-20"]]
