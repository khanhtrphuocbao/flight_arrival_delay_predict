import streamlit as st

st.set_page_config(page_title="US flight delays, early 2022", page_icon=":airplane:", layout="wide",
                   initial_sidebar_state="collapsed")  # keep the menu from covering the page on phones

st.html("<style>.block-container{padding-top:4rem}</style>")

st.navigation([
    st.Page("views/overview.py", title="Overview", icon=":material/monitoring:", default=True),
    st.Page("views/airlines.py", title="Airlines", icon=":material/airlines:"),
    st.Page("views/airports.py", title="Airports", icon=":material/location_on:"),
    st.Page("views/timing.py", title="Best time to fly", icon=":material/schedule:"),
    st.Page("views/predict.py", title="Predict a delay", icon=":material/calculate:"),
], position="top").run()
