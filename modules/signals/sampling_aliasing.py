"""Sampling and aliasing demo (Nyquist theorem)."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis


def run():
    st.header("Sampling and Aliasing Demo")
    st.write("Move the sampling rate below 2 × signal frequency and watch the samples describe a *different*, slower signal.")

    f = st.slider("Signal frequency f (Hz)", 1, 100, 10, key="alias_f")
    fs = st.slider("Sampling rate fs (Hz)", 2, 400, 60, key="alias_fs")

    nyquist = F.nyquist_rate(f)
    f_alias = F.alias_frequency(f, fs)
    if fs > nyquist:
        status, aliased = "Yes", False
    elif fs == nyquist:
        status, aliased = "Borderline", False
    else:
        status, aliased = "No - aliasing", True

    m1, m2, m3 = st.columns(3)
    m1.metric("Nyquist rate (2f)", f"{nyquist:g} Hz")
    m2.metric("Sampling OK?", status)
    m3.metric("Apparent frequency", f"{f_alias:.4g} Hz")
    if aliased:
        st.warning(f"A {f} Hz signal sampled at {fs} Hz looks like a {f_alias:.4g} Hz signal.")
    elif status == "Borderline":
        st.info("fs is exactly 2f. A cosine is still captured here, but a sine sampled at its zero crossings "
                "would give all zeros, so real systems sample above 2f.")

    # show about 3 cycles of the slowest-looking signal, but never more than 3 seconds
    visible_freq = f_alias if aliased and f_alias > 0 else f
    duration = min(3.0 / visible_freq, 3.0)
    t_fine = np.linspace(0, duration, int(min(60000, max(4000, 30 * f * duration))))
    t_s = np.arange(int(duration * fs) + 1) / fs

    fig, ax = new_fig(figsize=(9, 4))
    ax.plot(t_fine, np.cos(2 * np.pi * f * t_fine), label=f"Original ({f} Hz)", alpha=0.7)
    ax.stem(t_s, np.cos(2 * np.pi * f * t_s), linefmt="C1-", markerfmt="C1o", basefmt=" ", label="Samples")
    if aliased:
        ax.plot(t_fine, np.cos(2 * np.pi * f_alias * t_fine), "--", color="red", label=f"Alias ({f_alias:.3g} Hz)")
    style_axis(ax, "Sampling a cosine wave", "Time (s)", "Amplitude")
    ax.legend(loc="upper right")
    show(fig)
    st.latex(r"f_s> 2f_{max}\qquad f_{alias}=|f-k\,f_s|")
