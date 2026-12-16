"""FFT analyzer: generate a test signal and view its frequency spectrum."""
import numpy as np
import streamlit as st
from scipy import signal as sg

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import require_all_positive

SIGNALS = ["Sine", "Square", "Triangle", "Two-tone (sine + sine)"]


def make_signal(kind, t, f1, a1, f2, a2):
    if kind == "Sine":
        return a1 * np.sin(2 * np.pi * f1 * t)
    if kind == "Square":
        return a1 * sg.square(2 * np.pi * f1 * t)
    if kind == "Triangle":
        return a1 * sg.sawtooth(2 * np.pi * f1 * t, width=0.5)
    return a1 * np.sin(2 * np.pi * f1 * t) + a2 * np.sin(2 * np.pi * f2 * t)


def run():
    st.header("FFT Analyzer")
    kind = st.selectbox("Signal type", SIGNALS, key="fft_kind")

    c1, c2, c3, c4 = st.columns(4)
    f1 = c1.number_input("Frequency f1 (Hz)", min_value=1.0, value=50.0, format="%g", key="fft_f1")
    a1 = c2.number_input("Amplitude A1 (V)", min_value=0.01, value=1.0, format="%g", key="fft_a1")
    two_tone = kind.startswith("Two")
    f2 = c3.number_input("Frequency f2 (Hz)", min_value=1.0, value=120.0, format="%g", key="fft_f2", disabled=not two_tone)
    a2 = c4.number_input("Amplitude A2 (V)", min_value=0.01, value=0.5, format="%g", key="fft_a2", disabled=not two_tone)

    d1, d2, d3 = st.columns(3)
    fs = d1.number_input("Sampling rate fs (Hz)", min_value=10.0, value=1000.0, format="%g", key="fft_fs")
    duration = d2.number_input("Duration (s)", min_value=0.05, max_value=20.0, value=1.0, format="%g", key="fft_dur")
    noise = d3.slider("Noise std-dev (V)", 0.0, 2.0, 0.0, 0.05, key="fft_noise")
    use_hann = st.checkbox("Apply Hann window (reduces spectral leakage)", key="fft_hann")
    require_all_positive(f1=f1, fs=fs, duration=duration)

    n = int(fs * duration)
    if n < 16 or n > 400_000:
        st.error("Choose fs and duration so that the number of samples is between 16 and 400,000.")
        return

    t = np.arange(n) / fs
    x = make_signal(kind, t, f1, a1, f2, a2)
    if noise > 0:
        x = x + np.random.default_rng(0).normal(0, noise, n)

    f_max = max(f1, f2) if two_tone else f1
    if fs < F.nyquist_rate(f_max):
        st.warning(f"fs is below the Nyquist rate (2 × {f_max:g} = {2 * f_max:g} Hz): "
                   "the spectrum will show aliasing, so the peak is not at the true frequency.")
    if kind in ("Square", "Triangle"):
        st.info("Square and triangle waves contain odd harmonics (3·f1, 5·f1, ...) that appear as extra peaks. "
                "Harmonics above fs/2 fold back (alias) into the visible range.")

    freqs, amps = F.single_sided_spectrum(x, fs, use_hann)

    # strongest peaks
    peaks, _ = sg.find_peaks(amps, height=0.1 * amps.max() if amps.max() > 0 else None)
    top = sorted(peaks, key=lambda i: amps[i], reverse=True)[:5]
    if top:
        st.write("**Strongest peaks:**  " + ",  ".join(f"{freqs[i]:.4g} Hz ({amps[i]:.3g} V)" for i in top))

    fig, (ax1, ax2) = new_fig(2, 1, figsize=(9, 6))
    shown = min(n, max(int(4 * fs / f1), 50))
    ax1.plot(t[:shown] * 1000, x[:shown])
    style_axis(ax1, "Time domain", "Time (ms)", "Amplitude (V)")
    ax2.plot(freqs, amps, lw=1.5)
    ax2.set_xlim(0, min(fs / 2, max(10 * f_max, 200)))
    style_axis(ax2, "Single-sided amplitude spectrum", "Frequency (Hz)", "Amplitude (V)")
    show(fig)
    st.latex(r"X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-j2\pi kn/N}\qquad f_k=\frac{k\,f_s}{N}\qquad \Delta f=\frac{f_s}{N}")
    st.caption(f"Frequency resolution Δf = {fs / n:.4g} Hz" +
               ("  |  The noise uses a fixed random seed, so results are repeatable." if noise > 0 else ""))
