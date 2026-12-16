"""Reusable input checks for all tools."""
import math

import streamlit as st


def require_positive(value, name):
    """Show an error and stop the page if value is not greater than zero."""
    if value is None or not math.isfinite(value) or value <= 0:
        st.error(f"{name} must be a number greater than zero.")
        st.stop()
    return value


def require_all_positive(**named_values):
    """Check several values at once: require_all_positive(R=R, C=C)."""
    for name, value in named_values.items():
        require_positive(value, name)


def parse_number_list(text, max_items=50):
    """Parse '1, 2.5, 1e3' into a list of finite floats, or return None if invalid."""
    try:
        values = [float(v) for v in text.replace(" ", "").split(",") if v != ""]
    except ValueError:
        return None
    if not values or len(values) > max_items or not all(math.isfinite(v) for v in values):
        return None
    return values
