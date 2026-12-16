"""ECE unit converter: dB, dBm/dBW, frequency/wavelength, SI prefixes."""
import numpy as np
import streamlit as st

from utils import formulas as F

FREQ_UNITS = {"Hz": 1.0, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9}
SI_PREFIXES = {"pico (p)": 1e-12, "nano (n)": 1e-9, "micro (µ)": 1e-6, "milli (m)": 1e-3,
               "(none)": 1.0, "kilo (k)": 1e3, "mega (M)": 1e6, "giga (G)": 1e9, "tera (T)": 1e12}
MAX_DB = 300.0  # keeps 10^(dB/10) and 10^(dB/20) inside floating-point range


def _db_tab():
    kind_label = st.radio("Quantity", ["Power ratio", "Voltage / current ratio"], horizontal=True, key="uc_dbkind")
    kind = "power" if kind_label.startswith("Power") else "voltage"
    direction = st.radio("Convert", ["Ratio → dB", "dB → Ratio"], horizontal=True, key="uc_dbdir")
    if direction.startswith("Ratio"):
        ratio = st.number_input("Ratio (output / input)", min_value=1e-15, max_value=1e15, value=100.0,
                                format="%g", key="uc_ratio")
        st.metric("Gain", f"{float(F.to_db(ratio, kind)):.4g} dB")
    else:
        db = st.number_input("Gain (dB)", min_value=-MAX_DB, max_value=MAX_DB, value=20.0, format="%g", key="uc_db")
        st.metric("Ratio", f"{float(F.from_db(db, kind)):.6g} ×")
    st.latex(r"dB=10\log_{10}\frac{P_2}{P_1}=20\log_{10}\frac{V_2}{V_1}")


def _dbm_tab():
    direction = st.radio("Convert", ["mW → dBm", "dBm → mW"], horizontal=True, key="uc_dbmdir")
    if direction.startswith("mW"):
        p = st.number_input("Power (mW)", min_value=1e-15, max_value=1e15, value=1.0, format="%g", key="uc_pmw")
        dbm = float(F.mw_to_dbm(p))
        c1, c2 = st.columns(2)
        c1.metric("dBm", f"{dbm:.4g}")
        c2.metric("dBW", f"{dbm - 30:.4g}")
    else:
        dbm = st.number_input("Power (dBm)", min_value=-MAX_DB, max_value=MAX_DB, value=30.0, format="%g", key="uc_dbm")
        mw = float(F.dbm_to_mw(dbm))
        c1, c2 = st.columns(2)
        c1.metric("Power (mW)", f"{mw:.6g}")
        c2.metric("Power (W)", f"{mw / 1000:.6g}")
    st.latex(r"dBm=10\log_{10}\frac{P}{1\,mW}\qquad dBm=dBW+30")


def _wavelength_tab():
    c1, c2 = st.columns(2)
    vf = c2.number_input("Velocity factor (1.0 = free space)", min_value=0.1, max_value=1.0, value=1.0,
                         format="%g", key="uc_vf")
    velocity = F.C_LIGHT * vf
    direction = st.radio("Convert", ["Frequency → Wavelength", "Wavelength → Frequency"], horizontal=True, key="uc_wldir")
    if direction.startswith("Frequency"):
        value = c1.number_input("Frequency", min_value=1e-6, max_value=1e15, value=100.0, format="%g", key="uc_fv")
        unit = st.selectbox("Unit", list(FREQ_UNITS), index=2, key="uc_fu")
        f = value * FREQ_UNITS[unit]
        lam = float(F.wavelength(f, velocity))
        m1, m2, m3 = st.columns(3)
        m1.metric("Wavelength", f"{lam:.6g} m")
        m2.metric("Period T = 1/f", f"{1 / f:.4g} s")
        m3.metric("Angular freq ω = 2πf", f"{2 * np.pi * f:.5g} rad/s")
    else:
        lam = c1.number_input("Wavelength (m)", min_value=1e-12, max_value=1e12, value=3.0, format="%g", key="uc_lam")
        f = float(F.frequency_from_wavelength(lam, velocity))
        st.metric("Frequency", f"{f:.6g} Hz  ({f / 1e6:.6g} MHz)")
    st.latex(r"\lambda=\frac{v}{f}\qquad T=\frac{1}{f}\qquad \omega=2\pi f")


def _prefix_tab():
    c1, c2, c3 = st.columns(3)
    value = c1.number_input("Value", min_value=-1e30, max_value=1e30, value=4.7, format="%g", key="uc_sv")
    src = c2.selectbox("From", list(SI_PREFIXES), index=5, key="uc_sf")
    dst = c3.selectbox("To", list(SI_PREFIXES), index=4, key="uc_st")
    result = value * SI_PREFIXES[src] / SI_PREFIXES[dst]
    st.metric("Result", f"{result:.8g}  ({dst})")
    st.caption("Example: 4.7 kΩ = 4700 Ω, 100 nF = 0.1 µF.")


def run():
    st.header("Unit Converter")
    t1, t2, t3, t4 = st.tabs(["dB ↔ Ratio", "dBm / dBW ↔ Power", "Frequency ↔ Wavelength", "SI Prefixes"])
    with t1:
        _db_tab()
    with t2:
        _dbm_tab()
    with t3:
        _wavelength_tab()
    with t4:
        _prefix_tab()
