import pytest
from streamlit.testing.v1 import AppTest


@pytest.mark.parametrize("page", ["app.py", "pages/flight_stats_page_1.py", "pages/model_page_2.py"])
def test_page_renders_without_exception(page):
    app = AppTest.from_file(f"../{page}", default_timeout=180).run()
    assert not app.exception
