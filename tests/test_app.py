import datetime as dt

import pytest
from streamlit.testing.v1 import AppTest

VIEWS = ["overview", "airlines", "airports", "timing", "predict"]


def run(view, **filters):
    app = AppTest.from_file(f"../views/{view}.py", default_timeout=180)
    if filters:
        app.session_state["filters"] = filters
    return app.run()


@pytest.mark.parametrize("view", VIEWS)
def test_page_renders(view):
    app = run(view)
    assert not app.exception and app.title


@pytest.mark.parametrize("view", VIEWS[:4])
def test_page_survives_narrow_filters(view):
    app = run(view, dates=(dt.date(2022, 1, 5), dt.date(2022, 1, 5)), airlines=["HA"])
    assert not app.exception


def test_entry_point_opens_overview():
    app = AppTest.from_file("../app.py", default_timeout=180).run()
    assert not app.exception and "reliable" in app.title[0].value


def test_navigation_does_not_use_the_sidebar():
    app = AppTest.from_file("../app.py", default_timeout=180).run()
    assert not app.sidebar.children
