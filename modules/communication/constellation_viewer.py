"""Digital modulation constellation viewer (BPSK, QPSK, 8-PSK, 16-QAM, 64-QAM) with noise."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis

SCHEMES = ["BPSK", "QPSK", "8-PSK", "16-QAM", "64-QAM"]


def constellation(name):
    """Ideal constellation points normalised to unit average power."""
    if name == "BPSK":
        return np.array([-1, 1], dtype=complex)
    if name == "QPSK":
        return np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]) / np.sqrt(2)
    if name == "8-PSK":
        return np.exp(1j * 2 * np.pi * np.arange(8) / 8)
    m_total = int(name.split("-")[0])           # 16 or 64
    side = int(np.sqrt(m_total))
    levels = np.arange(-(side - 1), side, 2)
    grid = (levels[:, None] + 1j * levels[None, :]).ravel()
    return grid / np.sqrt(2 * (m_total - 1) / 3)


def simulate(points, snr_db, n_symbols, seed):
    rng = np.random.default_rng(seed)
    sigma = F.noise_sigma(F.snr_db_to_linear(snr_db))
    idx = rng.integers(0, len(points), n_symbols)
    tx = points[idx]
    rx = tx + sigma * (rng.normal(size=n_symbols) + 1j * rng.normal(size=n_symbols))
    decided = np.argmin(np.abs(rx[:, None] - points[None, :]), axis=1)
    ser = float(np.mean(decided != idx))
    return rx, ser


def run():
    st.header("Digital Modulation Constellation Viewer")
    c1, c2, c3 = st.columns(3)
    scheme = c1.selectbox("Modulation", SCHEMES, index=1, key="con_scheme")
    snr_db = c2.slider("SNR (dB)", -5, 35, 15, key="con_snr")
    n_symbols = c3.slider("Number of symbols", 200, 5000, 1500, 100, key="con_n")

    points = constellation(scheme)
    rx, ser = simulate(points, snr_db, n_symbols, seed=1)

    theory = F.theoretical_ser(scheme, F.snr_db_to_linear(snr_db))
    m1, m2, m3 = st.columns(3)
    m1.metric("Bits per symbol", f"{int(np.log2(len(points)))}")
    m2.metric("Simulated symbol error rate", f"{ser:.3g}" if ser > 0 else f"0 (none in {n_symbols})")
    m3.metric("Theoretical symbol error rate", f"{theory:.3g}",
              help="8-PSK uses the standard high-SNR approximation; the others are exact. "
                   "For BPSK the symbol error rate equals the bit error rate.")

    fig, ax = new_fig(figsize=(6, 6))
    ax.scatter(rx.real, rx.imag, s=8, alpha=0.35, label="Received")
    ax.scatter(points.real, points.imag, c="red", marker="x", s=80, label="Ideal points")
    ax.axhline(0, color="black", lw=0.6)
    ax.axvline(0, color="black", lw=0.6)
    ax.set_aspect("equal")
    style_axis(ax, f"{scheme} at {snr_db} dB SNR", "In-phase (I)", "Quadrature (Q)")
    ax.legend(loc="upper right")
    show(fig)
    st.latex(r"SNR_{dB}=10\log_{10}\frac{P_s}{P_n}\qquad \sigma=\sqrt{\frac{1}{2\,SNR}}\qquad BER_{BPSK}=\tfrac12\,\mathrm{erfc}\!\left(\sqrt{E_b/N_0}\right)")
    st.caption("SNR here means Es/N0 (symbol energy over noise density). Constellations are scaled to unit average "
               "power. Lower SNR spreads the received points until they cross decision boundaries (errors). "
               "With few symbols, a very small error rate can show as 0 in the simulation.")
