"""One test per bug found during the audit, run through the real app."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def open_tool(category, tool):
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.selectbox(key="category").select(category).run()
    at.sidebar.radio(key=f"tool_{category}").set_value(tool).run()
    return at


def test_convolution_of_two_single_values_does_not_crash():
    at = open_tool("Signals", "Convolution")
    at.selectbox(key="conv_x_kind").select("Custom").run()
    at.selectbox(key="conv_h_kind").select("Custom").run()
    at.text_input(key="conv_x_custom").set_value("5").run()
    at.text_input(key="conv_h_custom").set_value("2").run()
    assert not at.exception


@pytest.mark.parametrize("bad", ["inf", "nan", "1, abc", "1e999", ""])
def test_convolution_rejects_non_finite_custom_values(bad):
    at = open_tool("Signals", "Convolution")
    at.selectbox(key="conv_h_kind").select("Custom").run()
    at.text_input(key="conv_h_custom").set_value(bad).run()
    assert not at.exception
    assert len(at.error) == 1


@pytest.mark.parametrize("bad", ["nan", "inf", "1e999", "-5", "0", "abc", ""])
def test_resistor_list_rejects_bad_values(bad):
    at = open_tool("Analog", "Resistor Calculator")
    at.text_input(key="res_list").set_value(bad).run()
    assert not at.exception
    assert len(at.error) == 1
    assert not any("nan" in str(m.value).lower() or "inf" in str(m.value).lower()
                   for m in at.metric if m.label in ("Series", "Parallel"))


def test_rectifier_warns_instead_of_showing_nan_when_output_is_zero():
    at = open_tool("Analog", "Diode Rectifier")
    at.number_input(key="rect_vm").set_value(0.5).run()
    assert not at.exception
    assert len(at.warning) == 1
    assert not any("nan" in str(m.value).lower() for m in at.metric)


@pytest.mark.parametrize("kind", ["Sine", "Square", "Triangle"])
def test_fft_warns_about_aliasing_for_every_waveform(kind):
    at = open_tool("Signals", "FFT Analyzer")
    at.selectbox(key="fft_kind").select(kind).run()
    at.number_input(key="fft_f1").set_value(400.0).run()
    at.number_input(key="fft_fs").set_value(500.0).run()
    assert not at.exception
    assert any("Nyquist" in w.value for w in at.warning)


def test_sampling_exactly_at_nyquist_is_borderline_not_ok():
    at = open_tool("Signals", "Sampling and Aliasing")
    at.slider(key="alias_f").set_value(30).run()
    at.slider(key="alias_fs").set_value(60).run()
    status = {m.label: m.value for m in at.metric}["Sampling OK?"]
    assert status == "Borderline"


@pytest.mark.parametrize("value", [300.0, -300.0])
def test_unit_converter_handles_extreme_db_values(value):
    at = open_tool("Utilities", "Unit Converter")
    at.radio(key="uc_dbdir").set_value("dB → Ratio").run()      # these widgets only exist after switching
    at.radio(key="uc_dbmdir").set_value("dBm → mW").run()
    at.number_input(key="uc_db").set_value(value).run()
    at.number_input(key="uc_dbm").set_value(value).run()
    assert not at.exception
    assert not any("inf" in str(m.value).lower().split() or "nan" in str(m.value).lower().split() for m in at.metric)


def test_boolean_tool_accepts_textbook_notation():
    at = open_tool("Digital", "Boolean Simplifier")
    at.text_input(key="bool_expr").set_value("(A+B)'").run()
    assert not at.exception
    assert len(at.error) == 0


def test_constellation_shows_theory_for_every_scheme():
    at = open_tool("Communication", "Constellation Viewer")
    for scheme in ["BPSK", "QPSK", "8-PSK", "16-QAM", "64-QAM"]:
        at.selectbox(key="con_scheme").select(scheme).run()
        assert not at.exception
        assert "Theoretical symbol error rate" in [m.label for m in at.metric]
