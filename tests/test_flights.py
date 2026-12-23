import pandas as pd
import pytest

import flights as fl
from scripts.build_data import scheduled_hour


@pytest.fixture
def df():
    nan = float("nan")
    rows = pd.DataFrame({
        "date": pd.to_datetime(["2022-01-01"] * 3 + ["2022-01-02"] * 2), "airline": list("AABBB"),
        "dep_delay": [0, 20, nan, 5, 30], "arr_delay": [14, 15, nan, nan, 40]})
    return fl.add_status(rows.assign(**{c: 0 for c in fl.CAUSES}))


def test_status_definitions(df):
    assert df["late"].tolist() == [False, True, False, False, True]  # late starts at 15 minutes
    assert df["cancelled"].tolist() == [False, False, True, False, False]  # a diverted flight is not cancelled


def test_cancelled_flights_are_not_counted_as_on_time(df):
    s = fl.summary(df)
    assert s["late"] == pytest.approx(2 / 3) and s["cancelled"] == pytest.approx(1 / 5)
    assert fl.rates(df, "airline").loc["B", "late_share"] == 1


def test_histogram_keeps_every_arrival(df):
    df.loc[0, "arr_delay"], df.loc[1, "arr_delay"] = -300, 5000
    hist = fl.delay_histogram(df)
    assert hist["share"].sum() == pytest.approx(1)
    assert hist["share"].iloc[0] > 0 and hist["share"].iloc[-1] > 0


def test_scheduled_hour_crosses_midnight():
    hours = scheduled_hour(pd.Series([10.0, 2355.0, 1300.0, float("nan")]), pd.Series([30.0, -10.0, 65.0, float("nan")]))
    assert hours.tolist()[:3] == [23, 0, 11] and pd.isna(hours[3])


def test_published_totals():
    s = fl.summary(fl.load_flights())
    assert s["flights"] == 1_303_212
    assert s["late"] == pytest.approx(0.1991, abs=1e-4) and s["cancelled"] == pytest.approx(0.0451, abs=1e-4)
