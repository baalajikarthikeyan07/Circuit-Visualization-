"""Draw a logic-gate diagram from a Boolean expression (uses schemdraw)."""
import streamlit as st
from sympy.logic import simplify_logic

from utils.boolean_parser import parse_expression, to_gate_string


def draw_gates(gate_text, label="F"):
    """Return PNG bytes of the gate diagram."""
    from schemdraw.parsing import logicparse  # imported here so the app still loads if it is missing
    drawing = logicparse(gate_text, outlabel=label)
    return drawing.get_imagedata("png")


def run():
    st.header("Logic Gate Drawer")
    text = st.text_input("Boolean expression", "A & B | ~A & C", key="gate_expr",
                         help="Use single-letter variables with & | ~ ^ (or AND OR NOT XOR).")
    try:
        expr, _ = parse_expression(text)
    except ValueError as err:
        st.error(str(err))
        return

    simplified = simplify_logic(expr, form="dnf")
    tab1, tab2 = st.tabs(["Original expression", "Simplified expression"])
    for tab, e, caption in ((tab1, expr, "As typed"), (tab2, simplified, "After simplification")):
        with tab:
            st.code(f"F = {e}")
            try:
                st.image(draw_gates(to_gate_string(e)), caption=caption)
            except Exception as err:  # drawing a constant (True/False) or unusual form can fail
                st.warning(f"Could not draw this expression as gates ({err}).")
