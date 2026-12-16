"""Step-by-step convolution visualizer for short discrete signals."""
import numpy as np
import streamlit as st

from utils.plotting import new_fig, show, style_axis
from utils.validation import parse_number_list

KINDS = ["Rectangular pulse", "Triangular pulse", "Decaying exponential", "Ramp", "Unit impulse", "Custom"]


def make_sequence(kind, length, custom_text=""):
    """Build a short discrete sequence. Returns None for bad custom input."""
    n = np.arange(length)
    if kind == "Rectangular pulse":
        return np.ones(length)
    if kind == "Triangular pulse":
        half = (length - 1) / 2
        return 1 - np.abs(n - half) / (half + 1)
    if kind == "Decaying exponential":
        return 0.7 ** n
    if kind == "Ramp":
        return (n + 1) / length
    if kind == "Unit impulse":
        y = np.zeros(length)
        y[0] = 1.0
        return y
    vals = parse_number_list(custom_text, max_items=20)   # finite numbers only, at most 20 values
    return np.array(vals) if vals is not None else None


def _get(seq, idx):
    return seq[idx] if 0 <= idx < len(seq) else 0.0


def _signal_input(label, key, default_index):
    kind = st.selectbox(f"{label} shape", KINDS, index=default_index, key=f"{key}_kind")
    length = st.slider(f"{label} length", 2, 12, 5, key=f"{key}_len")
    custom = st.text_input(f"{label} custom values", "1, 2, 3", key=f"{key}_custom") if kind == "Custom" else ""
    return make_sequence(kind, length, custom)


def run():
    st.header("Convolution Visualizer")
    st.write("The output at index *n* is the sum of x[k] · h[n − k]. Slide *n* to see h flipped and moved across x.")

    c1, c2 = st.columns(2)
    with c1:
        x = _signal_input("x[n]", "conv_x", 0)
    with c2:
        h = _signal_input("h[n]", "conv_h", 2)
    if x is None or h is None:
        st.error("Custom values must be 1 to 20 finite numbers separated by commas, e.g. 1, 2, 3")
        return

    y = np.convolve(x, h)
    if not np.all(np.isfinite(y)):
        st.error("The values are too large to convolve. Use smaller numbers.")
        return
    if len(y) == 1:
        n = 0
        st.caption("The output has a single sample (both signals have length 1), so there is nothing to slide.")
    else:
        n = st.slider("Shift n", 0, len(y) - 1, 0, key="conv_n")

    k = np.arange(-(len(h) - 1), len(x) + len(h))
    xk = np.array([_get(x, i) for i in k])
    hk = np.array([_get(h, n - i) for i in k])

    fig, (ax1, ax2) = new_fig(2, 1, figsize=(9, 6))
    ax1.stem(k - 0.08, xk, linefmt="C0-", markerfmt="C0o", basefmt=" ", label="x[k]")
    ax1.stem(k + 0.08, hk, linefmt="C1-", markerfmt="C1s", basefmt=" ", label=f"h[{n} − k]")
    style_axis(ax1, "Flip h and slide it over x", "k", "Value")
    ax1.legend(loc="upper right")

    idx = np.arange(len(y))
    ax2.stem(idx[: n + 1], y[: n + 1], linefmt="C2-", markerfmt="C2o", basefmt=" ")
    ax2.plot(n, y[n], "ro", markersize=10, label=f"y[{n}] = {y[n]:.4g}")
    ax2.set_xlim(-1, len(y))
    span = max(float(np.max(np.abs(y))), 1e-12)
    ax2.set_ylim(min(0.0, float(y.min())) - 0.1 * span - 0.1, max(0.0, float(y.max())) + 0.1 * span + 0.1)
    style_axis(ax2, "Output y[n] = x[n] * h[n]", "n", "y[n]")
    ax2.legend(loc="upper right")
    show(fig)

    terms = [(int(i), _get(x, i), _get(h, n - i)) for i in range(len(x)) if _get(x, i) != 0 and _get(h, n - i) != 0]
    if terms:
        st.write(f"**y[{n}]** = " + " + ".join(f"{a:.3g}·{b:.3g}" for _, a, b in terms) + f" = **{y[n]:.4g}**")
    else:
        st.write(f"**y[{n}]** = 0 (the two signals do not overlap here)")
    st.latex(r"y[n]=\sum_k x[k]\,h[n-k]\qquad \text{output length}=N+M-1")
