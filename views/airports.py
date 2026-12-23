import numpy as np
import plotly.graph_objects as go
import streamlit as st

import flights as fl
import ui

st.title("Which airports see the most late flights?")
df = ui.filters()
places = ui.airports()


def label(code: str) -> str:
    return f"{places['city'].get(code, code)} ({code})"


table = fl.rates(df, "origin")
busy = table[table["arrived"] >= max(200, len(df) * 0.002)].copy()
if busy.empty:
    st.info("Too few flights per airport with these filters. Choose more dates or airlines.")
    st.stop()
busy["label"] = [label(c) for c in busy.index]

spots = busy.join(places[["lat", "lon"]]).dropna(subset=["lat"]).sort_values("flights", ascending=False)
fig = go.Figure(go.Scattergeo(
    lat=spots["lat"], lon=spots["lon"], text=spots["label"], customdata=np.stack([spots["late_share"], spots["flights"]], axis=-1),
    hovertemplate="%{text}<br>%{customdata[0]:.1%} arrived late<br>%{customdata[1]:,} flights<extra></extra>",
    marker=dict(size=np.sqrt(spots["flights"] / spots["flights"].max()) * 24 + 4, color=spots["late_share"], colorscale=ui.SEQUENTIAL,
                line=dict(color="white", width=1), opacity=0.92,
                colorbar=dict(title=dict(text="Late", side="top"), tickformat=".0%", thickness=12, orientation="h", y=-0.02, yanchor="top", len=0.6))))
fig.update_geos(scope="usa", bgcolor="rgba(0,0,0,0)", landcolor="#f3f4f6", subunitcolor="#d9dce1", lakecolor="white")
ui.show("Late flights by departure airport", ui.style(fig, 460),
        f"The {len(busy)} busiest airports. A bigger circle means more flights, a darker one more late arrivals. "
        "Puerto Rico lies outside this map but its airports can appear in the lists below.")

left, right = st.columns(2, gap="large")
count = min(10, max(1, len(busy) // 2))
limit = busy["late_share"].max() * 1.18 or 1
for column, title, part, color in (
        (left, "Most late flights", busy.nlargest(count, "late_share"), ui.BLUE),
        (right, "Fewest late flights", busy.nsmallest(count, "late_share"), ui.GRAY)):
    with column:
        fig = ui.ranked_bars(part["label"], part["late_share"], color, text=[f"{v:.0%}" for v in part["late_share"]],
                             custom=part["arrived"], hover="%{y}: %{x:.1%} late<br>%{customdata:,} arrivals<extra></extra>")
        fig.update_xaxes(visible=False, range=[0, limit])
        ui.show(title, ui.style(fig, 32 * count + 50), "Share of departing flights that arrived late, busiest airports only.")

st.markdown("#### Check your route")
one, two = st.columns(2)
origins = busy.sort_values("flights", ascending=False).index.tolist()
origin = one.selectbox("From", origins, format_func=label)
routes = fl.rates(df[df["origin"] == origin], "dest")
routes = routes[routes["arrived"] >= 20].sort_values("flights", ascending=False)
if routes.empty:
    st.info("No route from this airport has 20 arrivals with these filters.")
else:
    dest = two.selectbox("To", routes.index.tolist(), format_func=label)
    trip = df[(df["origin"] == origin) & (df["dest"] == dest)]
    s = fl.summary(trip)
    delay = trip["arr_delay"].dropna()
    cards = st.columns(4)
    cards[0].metric("Flights", f"{s['flights']:,}")
    cards[1].metric("Arrived late", f"{s['late']:.0%}", f"{(s['late'] - fl.summary(df)['late']) * 100:+.0f} points vs all routes", delta_color="inverse")
    cards[2].metric("Cancelled", f"{s['cancelled']:.1%}")
    cards[3].metric("9 in 10 land within", f"{max(delay.quantile(.9), 0):.0f} min", help="Minutes after the scheduled arrival")
    by_airline = fl.rates(trip, "airline")
    by_airline = by_airline[by_airline["arrived"] >= 20].sort_values("late_share")
    if len(by_airline) > 1:
        fig = ui.ranked_bars([ui.airlines()[c] for c in by_airline.index], by_airline["late_share"], text=[f"{v:.0%}" for v in by_airline["late_share"]],
                             custom=by_airline["arrived"], hover="%{y}: %{x:.1%} late<br>%{customdata:,} arrivals<extra></extra>")
        fig.update_xaxes(visible=False, range=[0, by_airline["late_share"].max() * 1.15 or 1])
        ui.show("Airlines on this route, most reliable first", ui.style(fig, 34 * len(by_airline) + 50), "Share of arrivals that were late. Airlines with fewer than 20 arrivals are left out.")
ui.definitions()
