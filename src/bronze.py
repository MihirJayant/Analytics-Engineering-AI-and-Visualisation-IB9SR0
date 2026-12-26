# bronze: copies the raw files into the database as they are, all as text
import hashlib
import logging
from datetime import timedelta

import pandas as pd

log = logging.getLogger("pipeline")


class WrongColumns(Exception):
    pass


def fingerprint(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def make_tables(con, sources):
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    con.execute("CREATE TABLE IF NOT EXISTS bronze.load_log (source VARCHAR, file_name VARCHAR, sha256 VARCHAR, rows_loaded INTEGER, loaded_at TIMESTAMP)")
    for name, source in sources.items():
        columns = ", ".join(f"{column} VARCHAR" for column in source["columns"])
        con.execute(f"CREATE TABLE IF NOT EXISTS bronze.{name} ({columns}, _file VARCHAR, _row INTEGER, _sha256 VARCHAR, _loaded_at TIMESTAMP)")


def load_file(con, name, file, columns, now):
    # same fingerprint = same file, even with a new name. Loading it again would count its loans twice
    sha = fingerprint(file)
    if con.execute("SELECT COUNT(*) FROM bronze.load_log WHERE sha256 = ?", [sha]).fetchall()[0][0] > 0:
        return "skipped", 0
    new_rows = pd.read_csv(file, dtype=str, keep_default_na=False)
    if set(new_rows.columns) != set(columns):
        raise WrongColumns(f"{file.name} has columns {sorted(new_rows.columns)}")
    new_rows = new_rows[columns].assign(_file=file.name, _row=range(1, len(new_rows) + 1), _sha256=sha, _loaded_at=now)
    con.execute("BEGIN")
    con.execute(f"INSERT INTO bronze.{name} SELECT * FROM new_rows")
    con.execute("INSERT INTO bronze.load_log VALUES (?, ?, ?, ?, ?)", [name, file.name, sha, len(new_rows), now])
    con.execute("COMMIT")
    return "loaded", len(new_rows)


def run(con, config, now, checks, full_refresh=False):
    if full_refresh:
        con.execute("DROP SCHEMA IF EXISTS bronze CASCADE")
    make_tables(con, config["sources"])
    for name, source in config["sources"].items():
        files = sorted(config["paths"]["raw"].glob(source["files"]))
        checks.add("bronze", name, "raw file is there", len(files) == 0, "fail")
        for number, file in enumerate(files):
            # every file gets its own load time. With the same time silver can't see which file is newer
            status, rows = load_file(con, name, file, source["columns"], now + timedelta(seconds=number))
            log.info(f"[bronze] {file.name}: {status}, {rows} rows")
        in_table = con.execute(f"SELECT COUNT(*) FROM bronze.{name}").fetchall()[0][0]
        in_log = con.execute("SELECT COALESCE(SUM(rows_loaded), 0) FROM bronze.load_log WHERE source = ?", [name]).fetchall()[0][0]
        checks.add("bronze", name, "rows in table = rows in load log", abs(in_table - in_log), "fail")
        checks.add("bronze", name, "not fewer rows than I wrote down", max(source["rows_at_least"] - in_table, 0), "fail")
