"""Shared filters and chart styling."""
from __future__ import annotations

import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import flights as fl

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
GRAY, INK, SOFT, GRID = "#c9ccd1", "#191919", "#666666", "#ececec"
SEQUENTIAL = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
FIRST, LAST = dt.date(2022, 1, 1), dt.date(2022, 3, 15)


@st.cache_resource(show_spinner="Loading 1.3 million flights")
def data() -> pd.DataFrame:
    return fl.load_flights()


@st.cache_data
def airlines() -> dict[str, str]:
    return fl.load_airlines()


@st.cache_data
def airports() -> pd.DataFrame:
    return fl.load_airports()


def filters() -> pd.DataFrame:
    """One filter row, remembered across pages. Stops the page when nothing is selected."""
    df, names = data(), airlines()
    codes = sorted(df["airline"].unique(), key=names.get)
    saved = st.session_state.setdefault("filters", {"dates": (FIRST, LAST), "airlines": []})
    left, right = st.columns([1, 2])
    dates = left.date_input("Dates", saved["dates"], min_value=FIRST, max_value=LAST, format="DD/MM/YYYY")
    chosen = right.multiselect("Airlines", codes, saved["airlines"], format_func=names.get, placeholder="All airlines")
    if len(dates) != 2:
        st.info("Pick an end date.")
        st.stop()
    st.session_state["filters"] = {"dates": dates, "airlines": chosen}
    mask = df["date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
    if chosen:
        mask &= df["airline"].isin(chosen)
    out = df[mask]
    if not out["arrived"].any():
        st.info("No arrivals match these filters.")
        st.stop()
    return out


def style(fig: go.Figure, height: int = 360, percent: str | None = None, legend: bool = False) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=16, t=40 if legend else 10, b=8), showlegend=legend,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=INK, size=13), bargap=0.25,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None, traceorder="normal"),
        hoverlabel=dict(bgcolor="white", font=dict(color=INK)))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, automargin=True, tickfont_color=SOFT, title_font=dict(color=SOFT, size=13))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, tickfont_color=SOFT, title_font=dict(color=SOFT, size=13))
    if percent:
        fig.update_layout({f"{percent}axis": dict(tickformat=".0%", rangemode="tozero")})
    return fig


def show(title: str, fig: go.Figure, note: str = "", key: str | None = None, table: pd.DataFrame | None = None) -> None:
    st.markdown(f"#### {title}")
    if note:
        st.caption(note)
    st.plotly_chart(fig, width="stretch", theme=None, key=key or title, config={"displayModeBar": False})
    if table is not None:
        with st.expander("Show the numbers"):
            st.dataframe(table, width="stretch")


def ranked_bars(names, values, color=BLUE, text=None, hover="%{y}: %{x}<extra></extra>", custom=None) -> go.Figure:
    """Horizontal bars, largest on top, with the value printed at the end."""
    fig = go.Figure(go.Bar(x=values, y=names, orientation="h", marker=dict(color=color, cornerradius=4), text=text,
                           textposition="outside", cliponaxis=False, customdata=custom, hovertemplate=hover))
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont_color=INK)
    return fig


def definitions() -> None:
    st.caption("Late means arriving 15 minutes or more after schedule. Late shares count flights that arrived. "
               "A flight with no departure record is counted as cancelled. Source: US Bureau of Transportation "
               "Statistics, 1 January to 15 March 2022.")
