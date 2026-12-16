"""Op-amp calculator: gain and input/output waveforms for common configurations."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import require_all_positive

CONFIGS = ["Inverting", "Non-inverting", "Summing (inverting)", "Difference", "Integrator"]


def run():
    st.header("Op-Amp Calculator")
    config = st.selectbox("Configuration", CONFIGS, key="oa_cfg")

    c1, c2, c3 = st.columns(3)
    vsat = c1.number_input("Supply rail ±Vsat (V)", min_value=1.0, value=12.0, format="%g", key="oa_vsat")
    amp = c2.number_input("Input amplitude (V peak)", min_value=0.001, value=1.0, format="%g", key="oa_amp")
    freq = c3.number_input("Input frequency (Hz)", min_value=0.1, value=1000.0, format="%g", key="oa_f")

    t = np.linspace(0, 3.0 / freq, 1500)
    v1 = amp * np.sin(2 * np.pi * freq * t)
    v2 = None

    r1c, r2c, r3c = st.columns(3)
    if config == "Inverting":
        rin = r1c.number_input("Rin (Ω)", min_value=1.0, value=1000.0, format="%g", key="oa_rin")
        rf = r2c.number_input("Rf (Ω)", min_value=1.0, value=10000.0, format="%g", key="oa_rf")
        gain = F.inverting_gain(rf, rin)
        vout = gain * v1
        st.latex(r"A_v=-\frac{R_f}{R_{in}}")
    elif config == "Non-inverting":
        rin = r1c.number_input("Rin to ground (Ω)", min_value=1.0, value=1000.0, format="%g", key="oa_rin2")
        rf = r2c.number_input("Rf (Ω)", min_value=1.0, value=9000.0, format="%g", key="oa_rf2")
        gain = F.noninverting_gain(rf, rin)
        vout = gain * v1
        st.latex(r"A_v=1+\frac{R_f}{R_{in}}")
    elif config == "Summing (inverting)":
        ra = r1c.number_input("R1 (Ω)", min_value=1.0, value=1000.0, format="%g", key="oa_r1s")
        rb = r2c.number_input("R2 (Ω)", min_value=1.0, value=2000.0, format="%g", key="oa_r2s")
        rf = r3c.number_input("Rf (Ω)", min_value=1.0, value=10000.0, format="%g", key="oa_rfs")
        v2 = st.number_input("V2: DC input (V)", value=0.5, format="%g", key="oa_v2s")
        gain = None
        vout = -rf * (v1 / ra + v2 / rb)
        st.latex(r"V_{out}=-R_f\left(\frac{V_1}{R_1}+\frac{V_2}{R_2}\right)")
        require_all_positive(R1=ra, R2=rb, Rf=rf)
    elif config == "Difference":
        ra = r1c.number_input("R1 = R2 (Ω)", min_value=1.0, value=1000.0, format="%g", key="oa_r1d")
        rf = r2c.number_input("Rf = R3 (Ω)", min_value=1.0, value=5000.0, format="%g", key="oa_rfd")
        v2 = st.number_input("V2: DC input (V)", value=1.0, format="%g", key="oa_v2d")
        st.caption("V1 (sine) goes to the inverting input, V2 (DC) to the non-inverting input.")
        gain = rf / ra
        vout = gain * (v2 - v1)
        st.latex(r"V_{out}=\frac{R_f}{R_1}\,(V_2-V_1)")
        require_all_positive(R1=ra, Rf=rf)
    else:  # Integrator
        rin = r1c.number_input("R (Ω)", min_value=1.0, value=10000.0, format="%g", key="oa_ri")
        c_uf = r2c.number_input("C (µF)", min_value=0.0001, value=0.1, format="%g", key="oa_ci")
        w = 2 * np.pi * freq
        # Vin = A sin(wt)  ->  Vout = -(1/RC) * integral(Vin dt) = A/(wRC) * cos(wt)
        vout = amp / (w * rin * c_uf * 1e-6) * np.cos(w * t)
        gain = None
        st.latex(r"V_{out}=-\frac{1}{RC}\int V_{in}\,dt \;\Rightarrow\; \text{for a sine input: } \frac{A}{\omega RC}\cos(\omega t)")
        st.caption("Ideal integrator, steady-state response (a real circuit also needs a resistor across C to avoid DC drift).")
        require_all_positive(R=rin, C=c_uf)

    clipped = np.clip(vout, -vsat, vsat)

    m1, m2 = st.columns(2)
    if gain is not None:
        m1.metric("Voltage gain Av", f"{gain:.4g}  ({20 * np.log10(abs(gain)):.3g} dB)")
    m2.metric("Peak output (before clipping)", f"{np.max(np.abs(vout)):.4g} V")
    if np.any(np.abs(vout) > vsat):
        st.warning(f"Output would exceed ±{vsat:g} V, so it is clipped (saturated) in the plot.")

    fig, ax = new_fig(figsize=(9, 4))
    ax.plot(t * 1000, v1, label="V1 (input)", alpha=0.8)
    if v2 is not None:
        ax.plot(t * 1000, np.full_like(t, v2), label="V2 (DC input)", alpha=0.8)
    ax.plot(t * 1000, clipped, label="Vout", lw=2)
    ax.axhline(vsat, ls="--", color="gray", lw=0.8)
    ax.axhline(-vsat, ls="--", color="gray", lw=0.8)
    style_axis(ax, f"{config} amplifier", "Time (ms)", "Voltage (V)")
    ax.legend(loc="upper right")
    show(fig)
