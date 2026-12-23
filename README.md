# US flight arrival-delay dashboard

A Streamlit app that explores US domestic flight delays in early 2022 and estimates arrival delay from departure delay.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://flight-arrival-delay-predict-baokhanhtrphuoc.streamlit.app/)

## What it shows

- **Flight stats:** delay causes, delay per airline, flight counts over time and a route map, on 1.3 million flights from 1 January to 15 March 2022.
- **Model:** linear regression on departure delay and departure time, with the evaluation shown next to a simple baseline.

Source: *Reporting Carrier On-Time Performance*, US Bureau of Transportation Statistics.

## Results

Trained on flights from 1–14 January 2022 and tested on 15–20 January (`data/cleaned/2022_full.csv`, 321,361 flights).

| Test flights | Model | R² | MAE | RMSE |
| --- | --- | ---: | ---: | ---: |
| Arrived at most 150 min late | Baseline: departure delay + mean offset | 0.707 | 10.10 min | 14.23 min |
| Arrived at most 150 min late | Linear regression | 0.708 | 10.10 min | 14.22 min |
| All flights | Baseline: departure delay + mean offset | 0.912 | 10.25 min | 14.59 min |
| All flights | Linear regression | 0.912 | 10.24 min | 14.57 min |

Reproduce with `python delay_model.py`.

**How to read this.** Departure delay carries nearly all of the signal: adding departure time and fitting coefficients barely improves on the baseline. R² is higher on all flights because a few very long delays stretch the variance, while the typical error stays near 10 minutes.

An earlier version of this README quoted R² = 0.93673 from the original course report, which used a larger extract. The data in this repository does not reproduce that number.

## Limitations

- The model needs the actual departure delay, so it helps only after take-off.
- The 150-minute filter uses the arrival delay itself, which is unknown in advance.
- Six test days in one winter month say little about other seasons.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Tests: `pip install pytest && pytest`

## Structure

```
app.py                       landing page
pages/flight_stats_page_1.py exploration and route map
pages/model_page_2.py        prediction and evaluation
delay_model.py               split, model, baseline and metrics
data/cleaned/                prepared extracts
```

## License

See [LICENSE](LICENSE).
