# every loan gets the right status, also right at the limits
import pandas as pd

from src.loan_rules import add_status
from tests.helpers import make_loans


def test_status_of_each_loan():
    loans = make_loans([
        ["L1", "A", "2025-01-01", "2025-01-22", "2025-01-10"],
        ["L2", "A", "2025-01-01", "2025-01-22", "2025-01-25"],
        ["L3", "A", "2025-01-10", "2025-01-31", "2025-01-05"],
        ["L4", "A", "2025-10-01", "2025-10-31", None],
        ["L5", "A", "2025-10-02", "2025-11-01", None],
    ])
    loans = add_status(loans, pd.Timestamp("2025-12-31"), 60)
    assert loans["loan_status"].tolist() == ["Returned on time", "Returned late", "Return date invalid", "Presumed lost", "Overdue"]
    assert loans["days_overdue"].tolist()[3:] == [61, 60]


def test_back_on_the_due_date_is_on_time():
    loans = add_status(make_loans([["L1", "A", "2025-01-01", "2025-01-22", "2025-01-22"]]), pd.Timestamp("2025-12-31"), 60)
    assert loans["loan_status"].tolist() == ["Returned on time"]
