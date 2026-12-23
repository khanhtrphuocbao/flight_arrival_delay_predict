import plotly.graph_objects as go
import streamlit as st

import flights as fl
import ui

st.title("When is the best time to fly?")
df = ui.filters()


def clock(hour: int) -> str:
    return f"{int(hour):02d}:00"


by_hour = fl.rates(df[df["arrived"]], "hour")
by_hour = by_hour[by_hour["arrived"] >= max(100, by_hour["arrived"].sum() * 0.005)]  # skip the few overnight flights
if len(by_hour) < 2:
    st.info("Too few flights per hour with these filters. Choose more dates or airlines.")
    st.stop()
best, worst = by_hour["late_share"].idxmin(), by_hour["late_share"].idxmax()

hours = [clock(h) for h in by_hour.index]
fig = go.Figure(go.Bar(x=hours, y=by_hour["late_share"], marker=dict(color=[ui.BLUE if h in (best, worst) else ui.GRAY for h in by_hour.index], cornerradius=4),
                       text=[f"{v:.0%}" if h in (best, worst) else "" for h, v in by_hour["late_share"].items()], textposition="outside", cliponaxis=False, constraintext="none", textangle=0,
                       customdata=by_hour["arrived"], hovertemplate="%{x}: %{y:.1%} late<br>%{customdata:,} arrivals<extra></extra>"))
fig.update_xaxes(title="Scheduled departure hour", showgrid=False)
ui.show("Delays build up through the day", ui.style(fig, 340, "y"),
        f"Share of arrivals that were late. Flights scheduled around {clock(best)} did best and around {clock(worst)} worst. Hours with very few flights are left out.")

left, right = st.columns([3, 2], gap="large")
with left:
    grid = fl.hour_by_weekday(df)
    grid = grid[[h for h in grid.columns if h in by_hour.index]]
    fig = go.Figure(go.Heatmap(z=grid.to_numpy(dtype=float), x=[clock(h) for h in grid.columns], y=grid.index, colorscale=ui.SEQUENTIAL, xgap=2, ygap=2,
                               colorbar=dict(title="Late", tickformat=".0%", thickness=12), hoverongaps=False, hovertemplate="%{y} %{x}: %{z:.1%} late<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(title="Scheduled departure hour", showgrid=False)
    ui.show("Every weekday, hour by hour", ui.style(fig, 360), "Darker means more late arrivals. Blank cells have fewer than 100 arrivals.")
with right:
    days = fl.rates(df, "weekday").reindex(range(1, 8)).fillna(0)
    fig = go.Figure()
    for column, name, color in (("late_share", "Late", ui.BLUE), ("cancelled_share", "Cancelled", ui.ORANGE)):
        fig.add_bar(x=fl.WEEKDAYS, y=days[column], name=name, marker=dict(color=color, cornerradius=4), hovertemplate="%{x}, " + name.lower() + ": %{y:.1%}<extra></extra>")
    fig.update_xaxes(showgrid=False)
    ui.show("By day of the week", ui.style(fig, 360, "y", legend=True), "Only about 11 weeks of data, so one storm can move a weekday.")
ui.definitions()
