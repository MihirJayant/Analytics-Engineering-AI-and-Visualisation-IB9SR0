# runs everything: bronze, silver, gold, then the CSV files for Tableau
import argparse
import sys
from datetime import datetime

import duckdb

from src import bronze, gold, silver
from src.checks import CheckFailed, Checks
from src.settings import PROJECT, load_config, start_log


def main(arguments=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=PROJECT / "config.yaml")
    parser.add_argument("--full-refresh", action="store_true", help="empty bronze first and load every file again")
    options = parser.parse_args(arguments)

    config = load_config(options.config)
    log = start_log(config["paths"]["log"])
    config["paths"]["database"].parent.mkdir(parents=True, exist_ok=True)
    checks = Checks()
    status = "stopped"
    with duckdb.connect(str(config["paths"]["database"])) as con:
        try:
            bronze.run(con, config, datetime.now(), checks, options.full_refresh)
            silver.run(con, config, checks)
            gold.run(con, config, checks)
            gold.export(con, config)
            status = "success"
        except (CheckFailed, bronze.WrongColumns) as problem:
            log.error(f"Stopped: {problem}")
        except Exception:
            log.exception("Stopped: an error that no check caught")
    checks.save_report(config["paths"]["report"], status)
    log.info(f"Finished: {status}, {len(checks.results)} checks")
    return 0 if status == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
