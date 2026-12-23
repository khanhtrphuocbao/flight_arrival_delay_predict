"""Arrival-delay regression used by the dashboard, kept free of Streamlit so it can be tested.

Run ``python delay_model.py`` to print the metrics quoted in the README.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FEATURES = ["DepDelay", "DepTime"]  # DepTime is minutes after midnight (1-1440)
TARGET = "ArrDelay"
MAX_ARR_DELAY = 150
TEST_START = "2022-01-15"
TEST_END = "2022-01-20"


@dataclass(frozen=True)
class Metrics:
    r2: float
    mae: float
    rmse: float


def score(y_true, y_pred) -> Metrics:
    return Metrics(
        r2=float(r2_score(y_true, y_pred)),
        mae=float(mean_absolute_error(y_true, y_pred)),
        rmse=float(np.sqrt(mean_squared_error(y_true, y_pred))),
    )


def select_rows(df: pd.DataFrame, max_arr_delay: float | None = MAX_ARR_DELAY) -> pd.DataFrame:
    """Keep 1-20 January; optionally drop flights that arrived very late.

    Filtering on the target is only possible after the flight has landed, so scores
    computed with it describe ordinary flights, not every flight.
    """
    rows = df[df["FlightDate"] <= TEST_END]
    if max_arr_delay is not None:
        rows = rows[rows[TARGET] <= max_arr_delay]
    return rows


def time_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train on the days before TEST_START, test on the days from it."""
    return df[df["FlightDate"] < TEST_START], df[df["FlightDate"] >= TEST_START]


def fit(train: pd.DataFrame) -> LinearRegression:
    return LinearRegression().fit(train[FEATURES], train[TARGET])


def predict_one(model: LinearRegression, dep_delay: float, hour: int, minute: int) -> float:
    row = pd.DataFrame([[dep_delay, hour * 60 + minute]], columns=FEATURES)
    return float(model.predict(row)[0])


def evaluate(df: pd.DataFrame, max_arr_delay: float | None = MAX_ARR_DELAY) -> dict[str, Metrics]:
    """Score the model next to a baseline: departure delay plus the mean train offset."""
    train, test = time_split(select_rows(df, max_arr_delay))
    offset = (train[TARGET] - train["DepDelay"]).mean()
    return {
        "baseline": score(test[TARGET], test["DepDelay"] + offset),
        "linear regression": score(test[TARGET], fit(train).predict(test[FEATURES])),
    }


def error_band(errors: pd.Series, coverage: float = 0.8) -> tuple[float, float]:
    """Range that holds the given share of test errors (actual minus predicted)."""
    tail = (1 - coverage) / 2
    return float(errors.quantile(tail)), float(errors.quantile(1 - tail))


if __name__ == "__main__":
    data = pd.read_csv("data/cleaned/2022_full.csv", parse_dates=["FlightDate"])
    for title, limit in (("ArrDelay <= 150 min", MAX_ARR_DELAY), ("all flights", None)):
        print(title)
        for name, m in evaluate(data, limit).items():
            print(f"  {name:18s} R2={m.r2:.3f}  MAE={m.mae:.2f} min  RMSE={m.rmse:.2f} min")
