"""Battery runtime calculator."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import require_all_positive


def _format_hours(hours):
    h = int(hours)
    m = int(round((hours - h) * 60))
    if m == 60:
        h, m = h + 1, 0
    return f"{h} h {m:02d} min"


def run():
    st.header("Battery Runtime Calculator")
    c1, c2 = st.columns(2)
    cap = c1.number_input("Battery capacity (mAh)", min_value=1.0, value=2000.0, format="%g", key="bat_cap")
    volt = c2.number_input("Nominal voltage (V)", min_value=0.1, value=3.7, format="%g", key="bat_v")

    mode = st.radio("Load specified as", ["Current (mA)", "Power (mW)"], horizontal=True, key="bat_mode")
    c3, c4, c5 = st.columns(3)
    if mode.startswith("Current"):
        load_ma = c3.number_input("Load current (mA)", min_value=0.01, value=200.0, format="%g", key="bat_i")
    else:
        p_mw = c3.number_input("Load power (mW)", min_value=0.01, value=740.0, format="%g", key="bat_p")
        load_ma = p_mw / volt                      # I = P / V
    eff = c4.slider("Efficiency (%)", 50, 100, 85, key="bat_eff")
    dod = c5.slider("Usable depth of discharge (%)", 50, 100, 90, key="bat_dod")
    require_all_positive(Capacity=cap, Voltage=volt, Load=load_ma)

    hours = F.battery_runtime_hours(cap, load_ma, eff / 100, dod / 100)
    energy_wh = volt * cap / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Estimated runtime", _format_hours(hours))
    m2.metric("Hours", f"{hours:.4g}")
    m3.metric("Battery energy", f"{energy_wh:.4g} Wh")
    m4.metric("C-rate (I / capacity)", f"{load_ma / cap:.3g} C")
    st.latex(r"t_{runtime}=\frac{Capacity_{mAh}\times\eta\times DoD}{I_{load,mA}}\qquad E_{Wh}=V\times Ah")

    currents = np.linspace(load_ma * 0.2, load_ma * 3, 200)
    fig, ax = new_fig(figsize=(8, 3.6))
    ax.plot(currents, F.battery_runtime_hours(cap, currents, eff / 100, dod / 100))
    ax.plot(load_ma, hours, "ro", label="Your load")
    style_axis(ax, "Runtime vs load current", "Load current (mA)", "Runtime (hours)")
    ax.legend()
    show(fig)

