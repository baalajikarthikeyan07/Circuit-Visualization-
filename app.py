"""Circuit and Waveform Visualizer: entry point.

Run with:  streamlit run app.py
"""
import matplotlib

matplotlib.use("Agg")  # headless backend: safe inside Streamlit on Windows, macOS and Linux

import streamlit as st

st.set_page_config(page_title="Circuit Visualizer", page_icon="⚡", layout="wide")

from modules.analog import filters, opamp_tool, rectifier_tool, resistor_tool
from modules.communication import constellation_viewer
from modules.digital import boolean_tool, kmap_solver, logic_gate_drawer
from modules.power import battery_runtime
from modules.signals import convolution_tool, fft_tool, sampling_aliasing
from modules.utilities import unit_converter

# category -> {tool name -> module with a run() function}
TOOLS = {
    "Analog": {
        "Resistor Calculator": resistor_tool,
        "RC/RLC Filters (Bode)": filters,
        "Op-Amp Calculator": opamp_tool,
        "Diode Rectifier": rectifier_tool,
    },
    "Signals": {
        "FFT Analyzer": fft_tool,
        "Sampling and Aliasing": sampling_aliasing,
        "Convolution": convolution_tool,
    },
    "Digital": {
        "Boolean Simplifier": boolean_tool,
        "K-Map Solver": kmap_solver,
        "Logic Gate Drawer": logic_gate_drawer,
    },
    "Communication": {
        "Constellation Viewer": constellation_viewer,
    },
    "Power": {
        "Battery Runtime": battery_runtime,
    },
    "Utilities": {
        "Unit Converter": unit_converter,
    },
}


def show_home():
    st.title("⚡ Circuit and Waveform Visualizer")
    st.write("An interactive toolbox for ECE students: pick a category in the sidebar, then a tool.")
    for category, tools in TOOLS.items():
        st.markdown(f"**{category}:** " + ", ".join(tools))
    st.caption(f"{sum(len(t) for t in TOOLS.values())} tools in total.")


st.sidebar.title("Circuit Visualizer")
category = st.sidebar.selectbox("Category", ["Home"] + list(TOOLS), key="category")

if category == "Home":
    show_home()
else:
    tool_name = st.sidebar.radio("Tool", list(TOOLS[category]), key=f"tool_{category}")
    TOOLS[category][tool_name].run()
