# the library rules I found in notebook 01
import numpy as np
import pandas as pd


def add_details(loans, items, members):
    # adds item type and category, and marks unknown members, unknown items and loans before the join date
    loans = loans.merge(items[["item_id", "item_type", "category"]], on="item_id", how="left", validate="many_to_one")
    loans = loans.merge(members[["member_id", "join_date"]], on="member_id", how="left", validate="many_to_one")
    loans["item_known"] = loans["item_id"].isin(items["item_id"])
    loans["member_known"] = loans["member_id"].isin(members["member_id"])
    loans["loan_before_join"] = loans["loan_date"] < loans["join_date"]
    return loans.drop(columns="join_date")


def add_status(loans, last_date, lost_after_days):
    # every loan gets one status. Not back and more than 60 days over = presumed lost
    loans = loans.copy()
    came_back = loans["return_date"].notna()
    good_return = came_back & (loans["return_date"] >= loans["loan_date"])
    late = good_return & (loans["return_date"] > loans["due_date"])
    overdue = (last_date - loans["due_date"]).dt.days
    loans["loan_status"] = np.select(
        [late, good_return, came_back, overdue <= 0, overdue <= lost_after_days],
        ["Returned late", "Returned on time", "Return date invalid", "On loan (not yet due)", "Overdue"],
        default="Presumed lost")
    loans["return_date_valid"] = good_return
    loans["days_late"] = (loans["return_date"] - loans["due_date"]).dt.days.clip(lower=0).where(good_return).astype("Int64")
    loans["days_overdue"] = overdue.clip(lower=0).where(~came_back).astype("Int64")
    loans["as_of_date"] = last_date
    return loans


def add_timeline(loans):
    # was the item still out on an earlier loan? And was it lent again later although it never came back?
    loans = loans.copy()
    out_until = loans["return_date"].where(loans["return_date_valid"], loans["loan_date"])
    out_until = out_until.mask(loans["return_date"].isna(), loans["as_of_date"])
    in_order = loans.assign(out_until=out_until).sort_values(["item_id", "loan_date", "loan_id"])
    longest_so_far = in_order.groupby("item_id")["out_until"].cummax()
    earlier_loans = longest_so_far.groupby(in_order["item_id"]).shift()
    loans["item_already_out"] = in_order["loan_date"] < earlier_loans
    last_loan = loans.groupby("item_id")["loan_date"].transform("max")
    loans["item_lent_again_later"] = loans["return_date"].isna() & (loans["loan_date"] < last_loan)
    return loans


def check_fines(loans, rules):
    # compares each fine with the rule. It fixes only 100 times too big and wrong sign, the rest stays as recorded
    loans = loans.copy()
    recorded = (loans["fine_recorded_gbp"] * 100).round()
    days_late = (loans["return_date"] - loans["due_date"]).dt.days.clip(lower=0)
    expected = (days_late * loans["item_type"].map(rules["fine_per_day"]).astype("float64")).clip(upper=rules["fine_cap"])
    expected = expected.mask(loans["category"].isin(rules["no_fine_categories"]), 0)
    expected = expected.where(loans["return_date_valid"] & loans["item_known"])
    looks_normal = recorded.between(0, rules["fine_cap"])
    cases = [
        (loans["return_date"].isna() & recorded.isna(), "not returned", np.nan),
        (expected.isna() & looks_normal, "kept: rule not checkable", recorded),
        (expected.isna() & recorded.isna(), "blank: rule not checkable", np.nan),
        (recorded == expected, "matches rule", recorded),
        (recorded.isna() & (expected == 0), "blank means no fine", 0),
        ((expected > 0) & (recorded == expected * 100), "fixed: 100 times too big", expected),
        ((expected > 0) & (recorded == -expected), "fixed: wrong sign", expected),
        (looks_normal, "kept: does not match rule", recorded),
    ]
    loans["fine_fix"] = np.select([case[0] for case in cases], [case[1] for case in cases], default="excluded: impossible value")
    loans["fine_gbp"] = (np.select([case[0] for case in cases], [case[2] for case in cases], default=np.nan) / 100).round(2)
    return loans
