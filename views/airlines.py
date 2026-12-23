import plotly.graph_objects as go
import streamlit as st

import flights as fl
import ui

st.title("Which airlines ran on time?")
df = ui.filters()
names = ui.airlines()

table = fl.rates(df, "airline")
table = table[table["arrived"] > 0].sort_values("late_share", ascending=False)
labels = [names[c] for c in table.index]
overall = fl.summary(df)["late"]
height = max(220, 30 * len(table) + 60)

left, right = st.columns(2, gap="large")
with left:
    fig = ui.ranked_bars(labels, table["late_share"], text=[f"{v:.0%}" for v in table["late_share"]],
                         custom=table["arrived"], hover="%{y}: %{x:.1%} late<br>%{customdata:,} arrivals<extra></extra>")
    fig.update_traces(textposition="inside", insidetextanchor="end", textfont_color="white")
    fig.add_vline(x=overall, line=dict(color=ui.INK, width=1.5, dash="dot"), layer="below")
    fig.update_xaxes(visible=False, range=[0, table["late_share"].max() * 1.15 or 1])
    ui.show("Share of arrivals that were late", ui.style(fig, height), f"The dotted line is the average, {overall:.1%}.")
with right:
    by_cancel = table.sort_values("cancelled_share", ascending=False)
    fig = ui.ranked_bars([names[c] for c in by_cancel.index], by_cancel["cancelled_share"], ui.ORANGE,
                         text=[f"{v:.1%}" for v in by_cancel["cancelled_share"]], custom=by_cancel["cancelled"],
                         hover="%{y}: %{x:.1%} cancelled<br>%{customdata:,} flights<extra></extra>")
    fig.update_xaxes(visible=False, range=[0, by_cancel["cancelled_share"].max() * 1.18 or 1])
    ui.show("Share of flights that were cancelled", ui.style(fig, height), "Being on time and showing up at all are different rankings.")

left, right = st.columns(2, gap="large")
with left:
    gap = table.sort_values("arr_delay", ascending=False)
    who = [names[c] for c in gap.index]
    fig = go.Figure()
    for name, dep, arr in zip(who, gap["dep_delay"], gap["arr_delay"]):
        fig.add_shape(type="line", x0=dep, x1=arr, y0=name, y1=name, line=dict(color=ui.GRAY, width=3), layer="below")
    for column, title, color in (("dep_delay", "At departure", ui.GRAY), ("arr_delay", "At arrival", ui.BLUE)):
        fig.add_scatter(x=gap[column], y=who, mode="markers", name=title, hovertemplate="%{y}, " + title.lower() + ": %{x:.1f} min<extra></extra>",
                        marker=dict(size=12, color="white" if column == "dep_delay" else color, line=dict(color="#7d838c" if column == "dep_delay" else color, width=2)))
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont_color=ui.INK)
    fig.update_xaxes(title="Average delay in minutes")
    ui.show("Time made up after departure", ui.style(fig, height + 40, legend=True), "A long line to the left means flights won back time against the schedule.")
with right:
    causes = fl.cause_per_arrival(df, "airline")
    causes = causes.loc[causes.sum(axis=1).sort_values(ascending=False).index]
    fig = go.Figure()
    for cause, color in zip(["Airline", "Late incoming aircraft", "Air traffic system", "Weather and security"], (ui.BLUE, ui.ORANGE, ui.AQUA, ui.YELLOW)):
        fig.add_bar(y=[names[c] for c in causes.index], x=causes[cause], name=cause, orientation="h",
                    marker=dict(color=color, line=dict(color="white", width=1.5)), hovertemplate="%{y}, " + cause.lower() + ": %{x:.1f} min<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont_color=ui.INK)
    fig.update_xaxes(title="Reported delay minutes per arriving flight")
    ui.show("Where each airline loses time", ui.style(fig, height + 40, legend=True), "Causes as reported by the airlines themselves.")

with st.expander("Show the numbers"):
    out = table[["flights", "late_share", "cancelled_share", "dep_delay", "arr_delay"]].set_axis(labels)
    out.columns = ["Flights", "Late", "Cancelled", "Departure delay (min)", "Arrival delay (min)"]
    st.dataframe(out.style.format({"Flights": "{:,}", "Late": "{:.1%}", "Cancelled": "{:.1%}", "Departure delay (min)": "{:.1f}", "Arrival delay (min)": "{:.1f}"}), width="stretch")
ui.definitions()
