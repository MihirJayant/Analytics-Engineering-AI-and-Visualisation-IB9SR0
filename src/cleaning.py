# small cleaning steps that silver uses
import pandas as pd


def clean_id(column):
    # ' b02' becomes 'B02', an empty ID becomes missing
    text = column.astype("string").str.strip().str.upper()
    return text.mask(text == "")


def clean_label(column, labels):
    # looks the spelling up in config.yaml. One I haven't seen before becomes Unknown
    text = column.astype("string").str.strip().str.lower()
    return text.map(labels).fillna("Unknown").astype(object)


def newest_rows(table, key):
    # if a loan is in two files, the newest file wins. Exact copies go too
    newest = table.groupby(key, dropna=False)["_loaded_at"].transform("max")
    load_columns = [column for column in table.columns if column.startswith("_")]
    return table[table["_loaded_at"] == newest].drop(columns=load_columns).drop_duplicates()


def read_dates(column, formats):
    # tries my three date styles one by one. A date it can't read stays empty, and silver stops the run
    text = column.astype("string").str.strip()
    dates = pd.to_datetime(text, format=formats[0], errors="coerce")
    for date_format in formats[1:]:
        dates = dates.fillna(pd.to_datetime(text, format=date_format, errors="coerce"))
    return dates


def to_pounds(column, unit):
    # 4000 pence become 40.00 pounds, and a cost like '£8.50' becomes 8.50
    text = column.astype("string").str.strip().str.replace("£", "").str.replace(",", "")
    amount = pd.to_numeric(text.mask(text == ""), errors="coerce").astype("float64")
    return amount / 100 if unit == "pence" else amount


def first_half(postcode):
    # ZZ5 6ZR becomes ZZ5. I don't need the full postcode of a member
    text = postcode.astype("string").str.upper().str.replace(" ", "")
    looks_right = text.str.fullmatch("[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2}").fillna(False)
    return text.str[:-3].where(looks_right).astype(object)
