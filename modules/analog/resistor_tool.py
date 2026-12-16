"""Resistor Calculator: series/parallel, voltage divider and Ohm's law."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import parse_number_list


def _series_parallel():
    text = st.text_input("Resistor values in ohms (comma separated)", "100, 220, 470", key="res_list")
    values = parse_number_list(text)
    if values is None or any(v <= 0 for v in values):
        st.error("Enter 1 to 50 positive, finite numbers separated by commas, e.g. 100, 220, 470")
        return
    c1, c2 = st.columns(2)
    c1.metric("Series", f"{F.series(*values):.4g} Ω")
    c2.metric("Parallel", f"{F.parallel(*values):.4g} Ω")
    st.latex(r"R_{series}=R_1+R_2+\dots \qquad \frac{1}{R_{parallel}}=\frac{1}{R_1}+\frac{1}{R_2}+\dots")


def _divider():
    c1, c2, c3 = st.columns(3)
    vin = c1.number_input("Vin (V)", value=12.0, key="div_vin")
    r1 = c2.number_input("R1 (Ω)", min_value=0.001, value=1000.0, format="%g", key="div_r1")
    r2 = c3.number_input("R2 (Ω)", min_value=0.001, value=2000.0, format="%g", key="div_r2")
    vout = F.voltage_divider(vin, r1, r2)
    current = vin / (r1 + r2)
    m1, m2 = st.columns(2)
    m1.metric("Vout", f"{vout:.4g} V")
    m2.metric("Current", f"{current * 1000:.4g} mA")
    st.latex(r"V_{out}=V_{in}\cdot\frac{R_2}{R_1+R_2}")

    r2_sweep = np.linspace(r2 / 10, r2 * 5, 200)
    fig, ax = new_fig(figsize=(8, 3.2))
    ax.plot(r2_sweep, F.voltage_divider(vin, r1, r2_sweep))
    ax.plot(r2, vout, "ro", label="Your value")
    style_axis(ax, "Vout as R2 changes", "R2 (Ω)", "Vout (V)")
    ax.legend()
    show(fig)


def _ohms_law():
    mode = st.radio("Find", ["Voltage (V)", "Current (I)", "Resistance (R)"], horizontal=True, key="ohm_mode")
    c1, c2 = st.columns(2)
    if mode.startswith("Voltage"):
        i = c1.number_input("Current (A)", value=0.01, format="%g", key="ohm_i1")
        r = c2.number_input("Resistance (Ω)", min_value=0.001, value=1000.0, format="%g", key="ohm_r1")
        v = i * r
    elif mode.startswith("Current"):
        v = c1.number_input("Voltage (V)", value=5.0, format="%g", key="ohm_v2")
        r = c2.number_input("Resistance (Ω)", min_value=0.001, value=1000.0, format="%g", key="ohm_r2")
        i = v / r
    else:
        v = c1.number_input("Voltage (V)", value=5.0, format="%g", key="ohm_v3")
        i = c2.number_input("Current (A)", value=0.005, format="%g", key="ohm_i3")
        if i == 0:
            st.error("Current must not be zero.")
            return
        r = v / i
        if r < 0:
            st.error("Resistance cannot be negative: check the signs of V and I.")
            return
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("V", f"{v:.4g} V")
    m2.metric("I", f"{i * 1000:.4g} mA")
    m3.metric("R", f"{r:.4g} Ω")
    m4.metric("Power", f"{v * i * 1000:.4g} mW")
    st.latex(r"V=I\cdot R \qquad P=V\cdot I=I^2R=\frac{V^2}{R}")


def run():
    st.header("Resistor Calculator")
    tab1, tab2, tab3 = st.tabs(["Series / Parallel", "Voltage Divider", "Ohm's Law"])
    with tab1:
        _series_parallel()
    with tab2:
        _divider()
    with tab3:
        _ohms_law()
