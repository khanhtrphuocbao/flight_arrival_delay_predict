import streamlit as st

st.set_page_config(page_title="US flight delays, early 2022", page_icon=":airplane:", layout="wide")
st.html("<style>.block-container{padding-top:4.5rem}</style>")

PAGES = [
    st.Page("views/overview.py", title="Overview", icon=":material/monitoring:", default=True),
    st.Page("views/airlines.py", title="Airlines", icon=":material/airlines:"),
    st.Page("views/airports.py", title="Airports", icon=":material/location_on:"),
    st.Page("views/timing.py", title="Best time to fly", icon=":material/schedule:"),
    st.Page("views/predict.py", title="Predict a delay", icon=":material/calculate:"),
]

# Streamlit's own menu becomes a drawer on phones. It stays open over the page after a tap and
# is remembered on reload, so the links are part of the page instead.
current = st.navigation(PAGES, position="hidden")
with st.container(horizontal=True, gap="small"):
    for page in PAGES:
        st.page_link(page, width="content")
current.run()
