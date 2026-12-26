# items that go out twice, and which fines get fixed
import pandas as pd

from src.loan_rules import add_status, add_timeline, check_fines
from tests.helpers import make_loans


def test_item_cannot_be_out_twice():
    loans = make_loans([
        ["L1", "A", "2025-01-01", "2025-01-22", "2025-01-10"],
        ["L2", "A", "2025-01-05", "2025-01-26", "2025-01-20"],
        ["L3", "A", "2025-01-20", "2025-02-10", "2025-01-25"],
        ["L4", "B", "2025-03-01", "2025-03-22", None],
        ["L5", "B", "2025-06-01", "2025-06-22", "2025-06-10"],
    ])
    loans = add_timeline(add_status(loans, pd.Timestamp("2025-12-31"), 60))
    assert loans["item_already_out"].tolist() == [False, True, False, False, True]
    assert loans["item_lent_again_later"].tolist() == [False, False, False, True, False]


def test_only_two_kinds_of_wrong_fines_are_fixed():
    rules = {"fine_per_day": {"Book": 20, "DVD": 100}, "fine_cap": 1000, "no_fine_categories": ["Children"]}
    loans = make_loans([["L1", "A", "2025-01-01", "2025-01-22", "2025-01-24"]] * 5)
    loans["item_type"] = ["Book", "Book", "DVD", "Book", "Book"]
    loans["category"] = ["Fiction", "Fiction", "Film", "Fiction", "Children"]
    loans["fine_recorded_gbp"] = [0.40, 40.00, -2.00, 3.00, None]
    loans["return_date_valid"] = True
    loans["item_known"] = True
    loans = check_fines(loans, rules)
    assert loans["fine_gbp"].tolist() == [0.40, 0.40, 2.00, 3.00, 0.00]
    assert loans["fine_fix"].tolist() == ["matches rule", "fixed: 100 times too big", "fixed: wrong sign", "kept: does not match rule", "blank means no fine"]


def test_no_fine_is_higher_than_the_cap():
    rules = {"fine_per_day": {"DVD": 100}, "fine_cap": 1000, "no_fine_categories": ["Children"]}
    loans = make_loans([["L1", "A", "2025-01-01", "2025-01-08", "2025-02-07"]])
    loans = loans.assign(item_type="DVD", category="Film", fine_recorded_gbp=10.00, return_date_valid=True, item_known=True)
    assert check_fines(loans, rules)["fine_fix"].tolist() == ["matches rule"]
