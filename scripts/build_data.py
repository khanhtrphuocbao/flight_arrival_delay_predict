"""Turn the prepared CSV into the compact files the dashboard loads.

    pip install airportsdata
    python scripts/build_data.py
"""
from pathlib import Path

import airportsdata
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
CAUSES = ["CarrierDelay", "LateAircraftDelay", "NASDelay", "WeatherDelay", "SecurityDelay"]


def scheduled_hour(dep_time: pd.Series, dep_delay: pd.Series) -> pd.Series:
    """Hour the flight was meant to leave. DepTime is the actual time, written as HHMM."""
    minutes = dep_time // 100 * 60 + dep_time % 100
    return ((minutes - dep_delay) % 1440 // 60).astype("Int8")


def build(raw: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({
        "date": raw["FlightDate"], "weekday": raw["DayOfWeek"].astype("int8"),
        "airline": raw["Reporting_Airline"].astype("category"),
        "origin": raw["Origin"].astype("category"), "dest": raw["Dest"].astype("category"),
        "hour": scheduled_hour(raw["DepTime"], raw["DepDelay"]),
        "dep_delay": raw["DepDelay"].astype("float32"), "arr_delay": raw["ArrDelay"].astype("float32"),
    })
    for cause in CAUSES:
        out[cause] = raw[cause].fillna(0).astype("int16")
    return out


if __name__ == "__main__":
    flights = build(pd.read_csv(DATA / "cleaned" / "2022.csv", parse_dates=["FlightDate"]))
    flights.to_parquet(DATA / "flights.parquet", index=False, compression="zstd")
    known = airportsdata.load("IATA")
    known.setdefault("PBI", {"city": "West Palm Beach", "lat": 26.6832, "lon": -80.0956})  # absent from the package
    codes = sorted(set(flights["origin"]) | set(flights["dest"]))
    rows = [{"code": c, "city": known[c]["city"], "lat": known[c]["lat"], "lon": known[c]["lon"]} for c in codes if c in known]
    pd.DataFrame(rows).to_csv(DATA / "airports.csv", index=False)
    print(f"{len(flights):,} flights, {len(rows)} of {len(codes)} airports located")
