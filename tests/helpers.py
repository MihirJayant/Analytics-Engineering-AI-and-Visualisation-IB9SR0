# makes small loan tables for my tests
import pandas as pd


def make_loans(rows):
    loans = pd.DataFrame(rows, columns=["loan_id", "item_id", "loan_date", "due_date", "return_date"])
    for column in ["loan_date", "due_date", "return_date"]:
        loans[column] = pd.to_datetime(loans[column])
    return loans
