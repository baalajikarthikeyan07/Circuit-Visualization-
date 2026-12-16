"""Boolean expression simplifier with truth table."""
import pandas as pd
import streamlit as st
from sympy import latex
from sympy.logic import simplify_logic

from utils.boolean_parser import minterms_of, parse_expression, truth_table

HELP = (
    "Variables: single letters (A, B, C...). Operators: & or * or AND, | or + or OR, "
    "~ or ! or NOT or A', ^ or XOR. Example: A & B | ~A & C"
)


def run():
    st.header("Boolean Expression Simplifier")
    text = st.text_input("Boolean expression", "A & B | ~A & C", help=HELP, key="bool_expr")
    st.caption(HELP)

    try:
        expr, variables = parse_expression(text)
    except ValueError as err:
        st.error(str(err))
        return

    names = [str(v) for v in variables]
    rows = truth_table(expr, variables)
    sop = simplify_logic(expr, form="dnf")
    pos = simplify_logic(expr, form="cnf")

    c1, c2 = st.columns(2)
    c1.subheader("Simplified (sum of products)")
    c1.code(str(sop))
    c2.subheader("Simplified (product of sums)")
    c2.code(str(pos))
    try:
        st.latex(latex(sop))
    except Exception:
        pass

    mins = minterms_of(expr, variables)
    st.write(f"**Variables:** {', '.join(names)}   |   **Minterms Σm:** {mins if mins else 'none'}")

    # check that the simplified form behaves the same as the original
    same = all(int(bool(sop.subs({v: bool(b) for v, b in zip(variables, combo)}))) == out for combo, out in rows)
    if same:
        st.success("Check passed: the simplified expression gives the same output for every input combination.")
    else:
        st.error("Simplified expression does not match the original (unexpected).")

    st.subheader("Truth table")
    df = pd.DataFrame([list(combo) + [out] for combo, out in rows], columns=names + ["Output"])
    st.dataframe(df, hide_index=True)

    with st.expander("Boolean laws reference"):
        st.markdown(
            "- De Morgan: (A·B)' = A' + B'  and  (A + B)' = A'·B'\n"
            "- Absorption: A + A·B = A\n"
            "- A + A'·B = A + B\n"
            "- A + A' = 1,  A·A' = 0\n"
            "- XOR: A ⊕ B = A'·B + A·B'"
        )
