# gold: runs each SQL file and builds one small table from it
import logging

log = logging.getLogger("pipeline")


def number(con, sql):
    return con.execute(sql).fetchall()[0][0]


def check_gold(con, checks):
    # gold must add up to the same loans and fines as silver. If not, a join went wrong
    loans = number(con, "SELECT COUNT(*) FROM silver.loans")
    checks.add("gold", "fact_loans", "one row per loan", number(con, "SELECT COUNT(*) - COUNT(DISTINCT loan_id) FROM gold.fact_loans"), "fail")
    checks.add("gold", "fact_loans", "same loans as silver", abs(number(con, "SELECT COUNT(*) FROM gold.fact_loans") - loans), "fail")
    checks.add("gold", "branch_monthly", "every branch has every month", number(con, "SELECT COUNT(DISTINCT branch_id) * COUNT(DISTINCT month) - COUNT(*) FROM gold.branch_monthly"), "fail")
    checks.add("gold", "branch_monthly", "same loans as silver", abs(number(con, "SELECT SUM(loans) FROM gold.branch_monthly") - loans), "fail")
    checks.add("gold", "branch_monthly", "same fines as silver", abs(float(number(con, "SELECT SUM(fines_gbp) FROM gold.branch_monthly")) - number(con, "SELECT SUM(fine_gbp) FROM silver.loans")) > 0.005, "fail")
    checks.add("gold", "outstanding_items", "same open loans as silver", abs(number(con, "SELECT COUNT(*) FROM gold.outstanding_items") - number(con, "SELECT COUNT(*) FROM silver.loans WHERE return_date IS NULL")), "fail")
    checks.add("gold", "item_usage", "same items as silver", abs(number(con, "SELECT COUNT(DISTINCT item_id) FROM gold.item_usage") - number(con, "SELECT COUNT(*) FROM silver.items")), "fail")
    checks.add("gold", "item_usage", "same loans as silver", abs(number(con, "SELECT SUM(loans) FROM gold.item_usage") - number(con, "SELECT COUNT(*) FROM silver.loans WHERE item_known")), "fail")
    checks.add("gold", "member_activity", "same members as silver", abs(number(con, "SELECT COUNT(DISTINCT member_id) FROM gold.member_activity") - number(con, "SELECT COUNT(*) FROM silver.members")), "fail")
    checks.add("gold", "member_activity", "same loans as silver", abs(number(con, "SELECT SUM(loans) FROM gold.member_activity") - number(con, "SELECT COUNT(*) FROM silver.loans WHERE member_known")), "fail")
    checks.add("gold", "member_activity", "same home loans as fact_loans", abs(number(con, "SELECT SUM(loans_at_home_branch) FROM gold.member_activity") - number(con, "SELECT SUM(at_member_home_branch) FROM gold.fact_loans")), "fail")


def run(con, config, checks):
    # if one check fails, everything is undone and the last good tables stay
    con.execute("CREATE SCHEMA IF NOT EXISTS gold")
    con.execute("BEGIN")
    try:
        for name in config["gold_tables"]:
            sql = (config["paths"]["sql"] / f"{name}.sql").read_text(encoding="utf-8")
            con.execute(f"CREATE OR REPLACE TABLE gold.{name} AS {sql}")
            log.info(f"[gold] {name}: {number(con, f'SELECT COUNT(*) FROM gold.{name}')} rows")
        check_gold(con, checks)
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise


def export(con, config):
    folder = config["paths"]["exports"]
    folder.mkdir(parents=True, exist_ok=True)
    for name in config["gold_tables"]:
        con.execute(f"COPY gold.{name} TO '{folder / f'gold_{name}.csv'}' (HEADER)")
        log.info(f"[export] gold_{name}.csv")
