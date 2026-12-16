"""RC / RLC filter analyzer with Bode plot (magnitude and phase)."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import require_all_positive

KINDS = ["RC Low-pass", "RC High-pass", "Series RLC Band-pass"]


def compute_response(kind, f, R, C, L):
    """Complex frequency response H(jw) for the chosen filter."""
    if kind == "RC Low-pass":
        return F.rc_lowpass_h(f, R, C)
    if kind == "RC High-pass":
        return F.rc_highpass_h(f, R, C)
    return F.rlc_bandpass_h(f, R, L, C)


def frequency_grid(centre, decades, Q=None):
    """Log-spaced frequencies around `centre`; extra dense points around a sharp resonance (high Q)."""
    grid = np.logspace(np.log10(centre) - decades, np.log10(centre) + decades, 1200)
    if Q is None:
        return grid
    half_width = min(float(decades), max(0.65 / Q, 1e-4))     # in decades; covers about +/-3 bandwidths
    dense = centre * 10.0 ** np.linspace(-half_width, half_width, 801)   # odd count includes f0 exactly
    return np.unique(np.concatenate([grid, dense]))


def run():
    st.header("RC / RLC Filter Analyzer (Bode Plot)")
    kind = st.selectbox("Filter type", KINDS, key="flt_kind")

    c1, c2, c3, c4 = st.columns(4)
    R = c1.number_input("R (Ω)", min_value=0.001, value=1000.0, format="%g", key="flt_r")
    C_uF = c2.number_input("C (µF)", min_value=0.0001, value=1.0, format="%g", key="flt_c")
    L_mH = c3.number_input("L (mH)", min_value=0.0001, value=10.0, format="%g", key="flt_l",
                           disabled=(kind != KINDS[2]))
    decades = c4.slider("Decades each side", 1, 4, 3, key="flt_dec")
    require_all_positive(R=R, C=C_uF, L=L_mH)

    C, L = C_uF * 1e-6, L_mH * 1e-3
    is_rlc = kind == KINDS[2]
    centre = F.resonant_freq(L, C) if is_rlc else F.cutoff_freq(R, C)

    Q = F.q_factor_series(R, L, C) if is_rlc else None
    f = frequency_grid(centre, decades, Q)
    H = compute_response(kind, f, R, C, L)
    mag_db = 20 * np.log10(np.abs(H) + 1e-12)
    phase = np.degrees(np.angle(H))

    # ---- metrics
    if is_rlc:
        f_lo, f_hi = F.rlc_band_edges(centre, Q)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Resonant frequency f0", f"{centre:.5g} Hz")
        m2.metric("Quality factor Q", f"{Q:.4g}")
        m3.metric("Bandwidth (f0/Q)", f"{F.bandwidth(centre, Q):.5g} Hz")
        m4.metric("-3 dB band edges", f"{f_lo:.5g} – {f_hi:.5g} Hz")
        st.latex(r"f_0=\frac{1}{2\pi\sqrt{LC}},\quad Q=\frac{1}{R}\sqrt{\frac{L}{C}},\quad BW=\frac{f_0}{Q}")
    else:
        m1, m2 = st.columns(2)
        m1.metric("Cutoff frequency fc", f"{centre:.5g} Hz")
        m2.metric("Time constant τ = RC", f"{F.time_constant(R, C) * 1000:.5g} ms")
        st.latex(r"f_c=\frac{1}{2\pi RC},\qquad |H|=\frac{1}{\sqrt{1+(\omega RC)^2}}")

    # ---- Bode plot
    fig, (ax1, ax2) = new_fig(2, 1, figsize=(9, 6), sharex=True)
    ax1.semilogx(f, mag_db, lw=2)
    ax1.axhline(-3, ls="--", color="gray", label="-3 dB")
    ax1.axvline(centre, ls=":", color="red", label=f"{'f0' if is_rlc else 'fc'} = {centre:.4g} Hz")
    if is_rlc:
        ax1.axvspan(f_lo, f_hi, color="orange", alpha=0.15, label="-3 dB band")
    ax1.set_ylim(-80, 5)
    style_axis(ax1, "Magnitude response", ylabel="Magnitude (dB)")
    ax1.legend(loc="lower left")
    ax2.semilogx(f, phase, color="C1", lw=2)
    ax2.axvline(centre, ls=":", color="red")
    style_axis(ax2, "Phase response", "Frequency (Hz)", "Phase (degrees)")
    show(fig)
