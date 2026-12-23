# US flight-delay dashboard

An interactive look at how reliable US domestic flights were from 1 January to 15 March 2022: 1.3 million flights, 17 airlines and 363 airports.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://flight-arrival-delay-predict-baokhanhtrphuoc.streamlit.app/)
[![CI](https://github.com/khanhtrphuocbao/flight_arrival_delay_predict/actions/workflows/ci.yml/badge.svg)](https://github.com/khanhtrphuocbao/flight_arrival_delay_predict/actions/workflows/ci.yml)

## What it answers

| Page | Question | Charts |
| --- | --- | --- |
| Overview | How reliable were flights? | disruption per day, spread of arrival delays, causes |
| Airlines | Who ran on time? | late and cancelled shares, delay at departure and arrival, causes per airline |
| Airports | Which airports see the most late flights? | map, best and worst airports, lookup for one route |
| Best time to fly | When are delays least likely? | by hour, by weekday, and both together |
| Predict a delay | The flight left late: when will it land? | estimate with a range, model check, comparison with a simple rule |

Date and airline filters carry over between pages.

## Main findings

- 19.9% of arrivals were at least 15 minutes late and 4.5% of flights were cancelled, yet the typical flight landed 7 minutes early.
- JetBlue had the highest late share (33%) and Delta the lowest (15%).
- Delays build up through the day: early-morning departures are the most reliable.
- Airlines blame 42% of delay minutes on themselves and 35% on the aircraft arriving late from its previous flight. Extreme weather accounts for 6%.

## Definitions

- **Late:** arrived 15 minutes or more after schedule, as the US Department of Transportation defines it. Shares count flights that arrived.
- **Cancelled:** no departure record. The prepared file has no cancellation column, so this is inferred.
- **Hour:** the scheduled departure hour, worked out from actual departure time and delay. Grouping by actual hour would make late evenings look worse, because delayed flights drift into them.

## The prediction model

Linear regression on departure delay and time, trained on 1–14 January 2022 and tested on 15–20 January (`data/cleaned/2022_full.csv`).

| Test flights | Model | R² | MAE | RMSE |
| --- | --- | ---: | ---: | ---: |
| Arrived at most 150 min late | Departure delay + mean offset | 0.707 | 10.10 min | 14.23 min |
| Arrived at most 150 min late | Linear regression | 0.708 | 10.10 min | 14.22 min |
| All flights | Departure delay + mean offset | 0.912 | 10.25 min | 14.59 min |
| All flights | Linear regression | 0.912 | 10.24 min | 14.57 min |

Departure delay carries nearly all the signal, so the model only matches a simple rule. Reproduce the table with `python delay_model.py`. The original course report quoted R² = 0.93673 on a larger extract, which the data here does not reproduce.

## Limitations

- Ten weeks of one winter, during the Omicron wave, say little about other seasons.
- Airlines report the causes themselves, and only for late arrivals.
- The model needs the actual departure delay, so it helps only after take-off.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Tests: `pip install pytest airportsdata && pytest`

## Structure

```
app.py                  navigation
views/                  one file per page
flights.py              metrics and definitions
delay_model.py          prediction model and its evaluation
ui.py                   filters and chart styling
scripts/build_data.py   turns the prepared CSV into data/flights.parquet
```

Source: *Reporting Carrier On-Time Performance*, US Bureau of Transportation Statistics. License: see [LICENSE](LICENSE).
