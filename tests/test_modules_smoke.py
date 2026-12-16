"""Opens every tool in the real app with its default inputs and checks nothing crashes."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _fresh():
    return AppTest.from_file(APP, default_timeout=60).run()


def _all_tools():
    at = _fresh()
    pairs = []
    for category in at.sidebar.selectbox(key="category").options:
        if category == "Home":
            continue
        at.sidebar.selectbox(key="category").select(category).run()
        for tool in at.sidebar.radio(key=f"tool_{category}").options:
            pairs.append((category, tool))
    return pairs


def test_home_page_loads():
    at = _fresh()
    assert not at.exception


def test_every_tool_runs_with_default_inputs():
    failures = []
    for category, tool in _all_tools():
        at = _fresh()
        at.sidebar.selectbox(key="category").select(category).run()
        at.sidebar.radio(key=f"tool_{category}").set_value(tool).run()
        if at.exception:
            failures.append((category, tool, [e.value for e in at.exception]))
    assert not failures, failures


def test_boolean_tool_with_six_variables_including_letter_f():
    """Regression: a variable named F must not clash with the output column."""
    at = _fresh()
    at.sidebar.selectbox(key="category").select("Digital").run()
    at.sidebar.radio(key="tool_Digital").set_value("Boolean Simplifier").run()
    at.text_input(key="bool_expr").set_value("A & B & C & D & E & F").run()
    assert not at.exception


def test_invalid_boolean_input_shows_error_not_crash():
    at = _fresh()
    at.sidebar.selectbox(key="category").select("Digital").run()
    at.sidebar.radio(key="tool_Digital").set_value("Boolean Simplifier").run()
    at.text_input(key="bool_expr").set_value("A $ B").run()
    assert not at.exception
    assert len(at.error) == 1
