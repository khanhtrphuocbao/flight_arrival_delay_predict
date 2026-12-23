"""Metrics behind the dashboard, free of Streamlit so they can be tested."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
LATE = 15  # minutes; the US Department of Transportation's definition of a late arrival
CAUSES = {
    "CarrierDelay": "Airline", "LateAircraftDelay": "Late incoming aircraft",
    "NASDelay": "Air traffic system", "WeatherDelay": "Extreme weather", "SecurityDelay": "Security",
}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load_flights(path: Path = DATA / "flights.parquet") -> pd.DataFrame:
    return add_status(pd.read_parquet(path))


def add_status(df: pd.DataFrame) -> pd.DataFrame:
    """A flight without a departure record is counted as cancelled, never as on time."""
    return df.assign(
        cancelled=df["dep_delay"].isna() & df["arr_delay"].isna(),
        arrived=df["arr_delay"].notna(),
        late=df["arr_delay"] >= LATE,
    )


def load_airlines() -> dict[str, str]:
    table = pd.read_csv(DATA / "L_UNIQUE_CARRIERS.csv", names=["code", "name"], keep_default_na=False)
    short = table["name"].str.replace(r"\s+(Inc\.|Co\.|LLC|Air Lines Inc\.|Airlines Inc\.|Airlines Co\.|Air Lines|Airlines|Airways)$", "", regex=True)
    return dict(zip(table["code"], short))


def load_airports() -> pd.DataFrame:
    return pd.read_csv(DATA / "airports.csv", keep_default_na=False).set_index("code")


def summary(df: pd.DataFrame) -> dict[str, float]:
    arrived = df["arrived"].sum()
    return {
        "flights": len(df),
        "late": df["late"].sum() / arrived if arrived else float("nan"),
        "cancelled": df["cancelled"].mean() if len(df) else float("nan"),
        "median_delay": float(df["arr_delay"].median()) if arrived else float("nan"),
        "late_minutes": float(df.loc[df["late"], "arr_delay"].mean()) if df["late"].any() else 0.0,
    }


def rates(df: pd.DataFrame, by) -> pd.DataFrame:
    """Flights, late share of arrivals and cancelled share of scheduled flights per group."""
    g = df.groupby(by, observed=True).agg(
        flights=("cancelled", "size"), arrived=("arrived", "sum"), late=("late", "sum"),
        cancelled=("cancelled", "sum"), dep_delay=("dep_delay", "mean"), arr_delay=("arr_delay", "mean"))
    g["late_share"] = g["late"] / g["arrived"].where(g["arrived"] > 0)
    g["cancelled_share"] = g["cancelled"] / g["flights"]
    return g


def daily_disruption(df: pd.DataFrame) -> pd.DataFrame:
    """Late and cancelled flights per day, both as a share of all scheduled flights."""
    g = df.groupby("date")[["late", "cancelled"]].mean()
    return g.rename(columns={"late": "Late", "cancelled": "Cancelled"})


def delay_histogram(df: pd.DataFrame, low: int = -60, high: int = 180, width: int = 5) -> pd.DataFrame:
    """Share of arrivals per bin. Flights outside the range go to the end bins."""
    delay = df["arr_delay"].dropna().astype(int).clip(low, high - 1)
    start = (delay - low) // width * width + low
    share = start.value_counts(normalize=True).reindex(range(low, high, width), fill_value=0)
    return pd.DataFrame({"start": share.index, "share": share.to_numpy(), "late": share.index >= LATE})


def cause_minutes(df: pd.DataFrame) -> pd.Series:
    return df[list(CAUSES)].sum().rename(CAUSES).sort_values(ascending=False)


def cause_per_arrival(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Average reported delay minutes per arriving flight, split by cause."""
    g = df[df["arrived"]].groupby(by, observed=True)[list(CAUSES)].mean().rename(columns=CAUSES)
    g["Weather and security"] = g.pop("Extreme weather") + g.pop("Security")
    return g


def hour_by_weekday(df: pd.DataFrame, min_flights: int = 100) -> pd.DataFrame:
    """Late share by weekday (rows) and scheduled departure hour (columns)."""
    g = rates(df[df["arrived"]], ["weekday", "hour"])
    table = g["late_share"].where(g["arrived"] >= min_flights).unstack("hour").reindex(range(1, 8))
    table.index = WEEKDAYS
    return table.dropna(axis=1, how="all").sort_index(axis=1)
