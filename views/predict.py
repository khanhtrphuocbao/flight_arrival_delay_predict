import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import delay_model as dm
import ui


@st.cache_resource(show_spinner="Training the model")
def prepare():
    full = pd.read_csv("data/cleaned/2022_full.csv", usecols=["FlightDate", "DepDelay", "DepTime", "ArrDelay"], parse_dates=["FlightDate"])
    train, test = dm.time_split(dm.select_rows(full))
    model = dm.fit(train)
    test = test.assign(predicted=model.predict(test[dm.FEATURES]))
    return model, test.assign(error=test["ArrDelay"] - test["predicted"]), dm.evaluate(full)


model, test, scores = prepare()
st.title("Your flight left late. When will it land?")

left, right = st.columns([2, 3], gap="large")
with left:
    delay = st.slider("Minutes late at departure", -30, 150, 30)
    leave = st.time_input("Actual departure time", dt.time(18, 0), step=900)
estimate = dm.predict_one(model, delay, leave.hour, leave.minute)
similar = test[test["DepDelay"].between(delay - 5, delay + 5)]
low, high = dm.error_band(similar["error"])


def words(minutes: float) -> str:
    return f"{abs(minutes):.0f} min {'late' if minutes >= 0 else 'early'}"


with right:
    st.metric("Expected arrival", words(estimate))
    st.write(f"In 8 of 10 test flights with a similar departure delay, the plane landed between **{words(estimate + low)}** and **{words(estimate + high)}**.")

left, right = st.columns(2, gap="large")
with left:
    groups = test.groupby(pd.cut(test["DepDelay"], range(-20, 151, 10)), observed=True)["ArrDelay"].quantile([.1, .5, .9]).unstack()
    x = [i.mid for i in groups.index]
    line = [dm.predict_one(model, v, 12, 0) for v in x]
    fig = go.Figure()
    fig.add_scatter(x=x + x[::-1], y=[*groups[.9], *groups[.1][::-1]], fill="toself", fillcolor="rgba(37,125,224,.16)", line_width=0, name="8 of 10 flights", hoverinfo="skip")
    fig.add_scatter(x=x, y=groups[.5], mode="markers", name="Typical flight", marker=dict(size=9, color=ui.BLUE), hovertemplate="Left %{x:.0f} min late, typically arrived %{y:.0f} min late<extra></extra>")
    fig.add_scatter(x=x, y=line, mode="lines", name="Model at noon", line=dict(color=ui.INK, width=2), hovertemplate="Model: %{y:.0f} min<extra></extra>")
    fig.update_xaxes(title="Departure delay (min)")
    fig.update_yaxes(title="Arrival delay (min)")
    ui.show("The model follows the typical flight", ui.style(fig, 380, legend=True), "Test flights from 15 to 20 January 2022, in 10-minute groups.")
with right:
    names = {"linear regression": "Model", "baseline": "Simple rule"}
    fig = ui.ranked_bars([names[k] for k in names], [scores[k].mae for k in names], [ui.BLUE, ui.GRAY], text=[f"{scores[k].mae:.2f} min" for k in names], hover="%{y}: %{x:.2f} min<extra></extra>")
    fig.update_xaxes(visible=False, range=[0, 13])
    ui.show("It only matches a simple rule", ui.style(fig, 190), "Average miss on test flights. The rule is departure delay plus the average change seen in training.")
    st.write("Departure delay carries nearly all the signal, so this page is an estimate and not a forecast before take-off.")
st.caption(f"Linear regression trained on 1 to 14 January 2022. R² is {scores['linear regression'].r2:.3f} on test flights. "
           "Flights arriving more than 150 minutes late are excluded, so very long delays are underestimated.")
