import plotly.graph_objects as go
import streamlit as st

import flights as fl
import ui

st.title("How reliable were US flights in early 2022?")
df = ui.filters()

s = fl.summary(df)
cards = st.columns(5)
cards[0].metric("Flights", f"{s['flights']:,}")
cards[1].metric("Arrived late", f"{s['late']:.1%}")
cards[2].metric("Cancelled", f"{s['cancelled']:.1%}")
early = s["median_delay"] < 0
cards[3].metric(f"Median, {'early' if early else 'late'}", f"{abs(s['median_delay']):.0f} min", help="Half of all flights landed at least this early." if early else "Half of all flights landed at least this late.")
cards[4].metric("Average wait when late", f"{s['late_minutes']:.0f} min")

daily = fl.daily_disruption(df)
worst = daily.sum(axis=1).idxmax()
fig = go.Figure()
for name, color in (("Late", ui.BLUE), ("Cancelled", ui.ORANGE)):
    fig.add_bar(x=daily.index, y=daily[name], name=name, marker=dict(color=color, line=dict(color="white", width=1)),
                hovertemplate="%{y:.1%}")
fig.update_layout(barmode="stack", hovermode="x unified")
fig.update_xaxes(hoverformat="%a %d %b", showgrid=False)
ui.show("Disruption day by day", ui.style(fig, 340, "y", legend=True),
        f"Share of scheduled flights. The worst day was {worst:%A} {worst.day} {worst:%B}, when "
        f"{daily.loc[worst].sum():.0%} of flights were late or cancelled.",
        table=daily.rename(index=lambda d: d.date()).style.format("{:.1%}"))

left, right = st.columns(2, gap="large")
with left:
    hist = fl.delay_histogram(df)
    label = [("Up to -55" if a == -60 else "175 or more" if a == 175 else f"{a} to {a + 5}") + " min" for a in hist["start"]]
    fig = go.Figure()
    for late, name, color in ((False, "On time", ui.GRAY), (True, "Late", ui.BLUE)):
        part = hist["late"] == late
        fig.add_bar(x=hist.loc[part, "start"] + 2.5, y=hist.loc[part, "share"], name=name, width=4.4, marker_color=color,
                    customdata=[t for t, keep in zip(label, part) if keep], hovertemplate="%{customdata}: %{y:.1%}<extra></extra>")
    fig.update_xaxes(title="Minutes after scheduled arrival (negative is early)", showgrid=False, dtick=30, tick0=-60)
    ui.show("Most flights land early, a few land very late", ui.style(fig, 360, "y", legend=True),
            "Share of arrivals in 5-minute steps. The last bar collects everything from 175 minutes.")
with right:
    causes = fl.cause_minutes(df)
    share = causes / max(causes.sum(), 1)
    fig = ui.ranked_bars(share.index, share, text=[f"{v:.1%}" for v in share], custom=causes / 60,
                         hover="%{y}: %{x:.1%}<br>%{customdata:,.0f} hours<extra></extra>")
    fig.update_xaxes(visible=False, range=[0, share.max() * 1.18])
    ui.show("What the delay minutes are blamed on", ui.style(fig, 360),
            "Share of reported delay minutes. Airlines report causes only for flights that arrive late.")
ui.definitions()
