import numpy as np
import pandas as pd
import pytest

import delay_model as dm


@pytest.fixture
def flights():
    rng = np.random.default_rng(0)
    dates = pd.date_range("2022-01-01", "2022-01-22")
    n = len(dates) * 50
    dep_delay = rng.normal(10, 20, n)
    dep_time = rng.integers(1, 1441, n)
    return pd.DataFrame({
        "FlightDate": np.repeat(dates, 50), "DepDelay": dep_delay, "DepTime": dep_time,
        "ArrDelay": dep_delay + 0.01 * dep_time - 7,
    })


def test_split_is_chronological_and_bounded(flights):
    train, test = dm.time_split(dm.select_rows(flights, None))
    assert train["FlightDate"].max() < test["FlightDate"].min()
    assert test["FlightDate"].max() == pd.Timestamp(dm.TEST_END)


def test_target_filter_is_optional(flights):
    flights.loc[0, "ArrDelay"] = 900
    assert dm.select_rows(flights)["ArrDelay"].max() <= dm.MAX_ARR_DELAY
    assert dm.select_rows(flights, None)["ArrDelay"].max() == 900


def test_model_recovers_linear_rule_and_beats_baseline(flights):
    result = dm.evaluate(flights)
    assert result["linear regression"].r2 > 0.999
    assert result["linear regression"].mae < result["baseline"].mae


def test_prediction_uses_minutes_after_midnight(flights):
    model = dm.fit(flights)
    assert dm.predict_one(model, 10, 18, 30) == pytest.approx(10 + 0.01 * 1110 - 7)
