# my three date styles, pence to pounds, and the first half of the postcode
import pandas as pd

from src.cleaning import first_half, read_dates, to_pounds

FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"]


def test_three_date_styles_give_the_same_day():
    dates = read_dates(pd.Series(["2025-03-08", "08/03/2025", "08 Mar 2025"]), FORMATS)
    assert dates.tolist() == [pd.Timestamp("2025-03-08")] * 3


def test_unknown_date_style_stays_empty():
    assert read_dates(pd.Series(["2025.03.08", "13/13/2025", ""]), FORMATS).isna().all()


def test_money_becomes_pounds():
    assert to_pounds(pd.Series(["4000", "40"]), "pence").tolist() == [40.0, 0.4]
    assert to_pounds(pd.Series(["£12.50"]), "pounds").tolist() == [12.5]


def test_only_first_half_of_postcode_stays():
    assert first_half(pd.Series(["zz43js", "ZZ4 3JS"])).tolist() == ["ZZ4", "ZZ4"]
    assert first_half(pd.Series(["", "hello"])).isna().all()
