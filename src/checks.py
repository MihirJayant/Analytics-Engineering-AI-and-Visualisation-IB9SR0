# each check counts bad rows. warn = write it in the report and go on, fail = stop the run
import logging

import pandas as pd

log = logging.getLogger("pipeline")


class CheckFailed(Exception):
    pass


class Checks:
    def __init__(self):
        self.results = []

    def add(self, layer, table, rule, bad_rows, action):
        bad_rows = int(bad_rows)
        result = "pass" if bad_rows == 0 else action.upper()
        self.results.append([layer, table, rule, bad_rows, action, result])
        message = f"[{layer}] {table}: {rule} -> {bad_rows} ({result})"
        if result == "pass":
            log.info(message)
        else:
            log.warning(message)
        if result == "FAIL":
            raise CheckFailed(message)

    def table(self):
        return pd.DataFrame(self.results, columns=["layer", "table_name", "rule", "bad_rows", "action", "result"])

    def save_report(self, file, status):
        lines = ["# Latest run", "", f"Status: {status}", "", "| Layer | Table | Rule | Bad rows | Action | Result |", "| --- | --- | --- | --- | --- | --- |"]
        lines += ["| " + " | ".join(str(value) for value in row) + " |" for row in self.results]
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("\n".join(lines) + "\n", encoding="utf-8")
