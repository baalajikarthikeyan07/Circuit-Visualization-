"""Shared Matplotlib helpers so every graph looks consistent."""
import matplotlib

matplotlib.use("Agg")  # headless backend: safe inside Streamlit's worker threads on every OS

import matplotlib.pyplot as plt  # noqa: E402  (must come after matplotlib.use)
import streamlit as st  # noqa: E402


def new_fig(nrows=1, ncols=1, figsize=(9, 4), sharex=False):
    """Create a figure and axes."""
    return plt.subplots(nrows, ncols, figsize=figsize, sharex=sharex)


def style_axis(ax, title="", xlabel="", ylabel="", grid=True):
    """Apply title, labels and grid to an axis."""
    if title:
        ax.set_title(title)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if grid:
        ax.grid(True, alpha=0.3)


def show(fig):
    """Display a figure in Streamlit, then free its memory."""
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
