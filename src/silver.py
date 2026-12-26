# silver: cleans the four tables, flags the strange rows and checks everything before it saves
import logging

import pandas as pd

from src.cleaning import clean_id, clean_label, first_half, newest_rows, read_dates, to_pounds
from src.loan_rules import add_details, add_status, add_timeline, check_fines

log = logging.getLogger("pipeline")


def read_bronze(con, name, config):
    # one table from bronze, with clean IDs and only the newest row for each key
    table = con.execute(f"SELECT * FROM bronze.{name}").df()
    for column in table.columns:
        if column.endswith("_id"):
            table[column] = clean_id(table[column])
    return len(table), newest_rows(table, config["sources"][name]["key"])


def cannot_read(raw, dates):
    # there is a date in the file, but none of my three styles fits
    return ((raw.str.strip() != "") & dates.isna()).sum()


def make_branches(con, config, checks):
    _, branches = read_bronze(con, "branches", config)
    checks.add("silver", "branches", "one row per branch_id", branches["branch_id"].duplicated().sum(), "fail")
    return branches.sort_values("branch_id")


def make_items(con, config, checks, branches):
    _, items = read_bronze(con, "items", config)
    items["category"] = clean_label(items["category"], config["labels"]["category"])
    items["replacement_cost_gbp"] = to_pounds(items["replacement_cost"], "pounds").round(2)
    checks.add("silver", "items", "one row per item_id", items["item_id"].duplicated().sum(), "fail")
    checks.add("silver", "items", "category is a known label", (items["category"] == "Unknown").sum(), "warn")
    checks.add("silver", "items", "replacement cost is missing", items["replacement_cost_gbp"].isna().sum(), "warn")
    checks.add("silver", "items", "replacement cost is not negative", (items["replacement_cost_gbp"] < 0).sum(), "fail")
    checks.add("silver", "items", "home branch exists", (~items["home_branch_id"].isin(branches["branch_id"])).sum(), "warn")
    return items.drop(columns="replacement_cost").sort_values("item_id")


def make_members(con, config, checks, branches):
    raw_rows, members = read_bronze(con, "members", config)
    checks.add("silver", "members", "exact copies removed", raw_rows - len(members), "warn")
    join_date = read_dates(members["join_date"], config["date_formats"])
    checks.add("silver", "members", "join_date can be read", cannot_read(members["join_date"], join_date), "fail")
    members["join_date"] = join_date
    members["age_band"] = clean_label(members["age_band"], config["labels"]["age_band"])
    members["age_band_order"] = members["age_band"].map({band: i for i, band in enumerate(config["age_band_order"], 1)}).fillna(9).astype(int)
    members["postcode_area"] = first_half(members["postcode"])
    # now date and postcode have one style, so the 8 members who come twice are exact copies too
    before = len(members)
    members = members.drop(columns="postcode").drop_duplicates()
    checks.add("silver", "members", "same member in another format", before - len(members), "warn")
    checks.add("silver", "members", "one row per member_id", members["member_id"].duplicated().sum(), "fail")
    checks.add("silver", "members", "age_band is a known label", (members["age_band"] == "Unknown").sum(), "warn")
    checks.add("silver", "members", "membership_type is a known label", (~members["membership_type"].isin(config["membership_types"])).sum(), "warn")
    checks.add("silver", "members", "postcode is missing", members["postcode_area"].isna().sum(), "warn")
    checks.add("silver", "members", "home branch exists", (~members["home_branch_id"].isin(branches["branch_id"])).sum(), "warn")
    return members.sort_values("member_id")


def make_loans(con, config, checks, branches, items, members):
    rules = config["rules"]
    raw_rows, loans = read_bronze(con, "loans", config)
    checks.add("silver", "loans", "exact copies removed", raw_rows - len(loans), "warn")
    checks.add("silver", "loans", "one row per loan_id", loans["loan_id"].duplicated().sum(), "fail")
    checks.add("silver", "loans", "branch exists", (~loans["branch_id"].isin(branches["branch_id"])).sum(), "fail")
    for column in ["loan_date", "due_date", "return_date"]:
        dates = read_dates(loans[column], config["date_formats"])
        checks.add("silver", "loans", f"{column} can be read", cannot_read(loans[column], dates), "fail")
        loans[column] = dates
    # the last date in the file is "today" for every open loan, so one wrong year would change all of them
    future = loans[["loan_date", "return_date"]].max(axis=1) > pd.Timestamp.now()
    checks.add("silver", "loans", "no date in the future", future.sum(), "fail")
    loans["fine_recorded_gbp"] = to_pounds(loans["fine_pence"], "pence")
    last_date = pd.concat([loans["loan_date"], loans["return_date"]]).max()
    # status, overlaps and fines: these rules are in loan_rules.py
    loans = add_details(loans.drop(columns="fine_pence"), items, members)
    loans = add_status(loans, last_date, rules["lost_after_days"])
    loans = add_timeline(loans)
    loans = check_fines(loans, rules)

    # books get 21 days, audiobooks 14 and DVDs 7
    loan_days = (loans["due_date"] - loans["loan_date"]).dt.days
    wrong_days = loans["item_known"] & (loan_days != loans["item_type"].map(rules["loan_days"]))
    checks.add("silver", "loans", "loan length fits the item type", wrong_days.sum(), "fail")
    checks.add("silver", "loans", "member is in the member list", (~loans["member_known"]).sum(), "warn")
    checks.add("silver", "loans", "item is in the item list", (~loans["item_known"]).sum(), "warn")
    checks.add("silver", "loans", "returned before it was lent", (loans["loan_status"] == "Return date invalid").sum(), "warn")
    checks.add("silver", "loans", "lent before the member joined", loans["loan_before_join"].sum(), "warn")
    checks.add("silver", "loans", "lent while the item was still out", loans["item_already_out"].sum(), "warn")
    checks.add("silver", "loans", "no return date, but lent again later", loans["item_lent_again_later"].sum(), "warn")
    for label in ["blank means no fine", "fixed: 100 times too big", "fixed: wrong sign", "kept: does not match rule", "excluded: impossible value"]:
        checks.add("silver", "loans", f"fine {label}", (loans["fine_fix"] == label).sum(), "warn")
    out_of_range = ~loans["fine_gbp"].dropna().between(0, rules["fine_cap"] / 100)
    checks.add("silver", "loans", "fine is between 0 and the cap", out_of_range.sum(), "fail")
    return loans.sort_values("loan_id")


def run(con, config, checks):
    branches = make_branches(con, config, checks)
    items = make_items(con, config, checks, branches)
    members = make_members(con, config, checks, branches)
    loans = make_loans(con, config, checks, branches, items, members)
    con.execute("CREATE SCHEMA IF NOT EXISTS silver")
    # all four tables are saved together. If one goes wrong, the old ones stay
    con.execute("BEGIN")
    for name, clean_table in [("branches", branches), ("items", items), ("members", members), ("loans", loans)]:
        con.execute(f"CREATE OR REPLACE TABLE silver.{name} AS SELECT * FROM clean_table")
        log.info(f"[silver] {name}: {len(clean_table)} rows")
    con.execute("COMMIT")
