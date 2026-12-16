"""Karnaugh map solver for 2, 3 or 4 variables (supports don't-cares)."""
import matplotlib.patches as patches
import streamlit as st
from sympy import Symbol
from sympy.logic.boolalg import BooleanFalse, BooleanTrue, POSform, SOPform
from sympy import Or

from utils.plotting import new_fig, show

GRAY = [0, 1, 3, 2]
COLORS = ["#e41a1c", "#377eb8", "#4daf4a", "#ff7f00", "#984ea3", "#a65628", "#f781bf", "#999999"]


def layout(n):
    """Return (row_values, col_values, row_bits, col_bits) using Gray code order."""
    if n == 2:
        return [0, 1], [0, 1], 1, 1
    if n == 3:
        return [0, 1], GRAY, 1, 2
    return GRAY, GRAY, 2, 2


def groups_of(expr, symbols, n):
    """Return [(term, [covered minterms])] for each product term in a SOP expression."""
    if isinstance(expr, BooleanFalse):
        return []
    terms = [expr] if isinstance(expr, BooleanTrue) or not isinstance(expr, Or) else list(expr.args)
    result = []
    for term in terms:
        covered = []
        for m in range(2 ** n):
            bits = format(m, f"0{n}b")
            assign = {s: bool(int(b)) for s, b in zip(symbols, bits)}
            if bool(term.subs(assign)):
                covered.append(m)
        result.append((term, covered))
    return result


def draw_kmap(n, names, minterms, dontcares, groups):
    rows, cols, rbits, cbits = layout(n)
    nrows, ncols = len(rows), len(cols)
    fig, ax = new_fig(figsize=(1.3 * ncols + 1.8, 1.1 * nrows + 1.6))

    pos = {}
    for r, rv in enumerate(rows):
        for c, cv in enumerate(cols):
            m = (rv << cbits) | cv
            y = nrows - 1 - r
            pos[m] = (c, y)
            ax.add_patch(patches.Rectangle((c, y), 1, 1, fill=False, ec="black", lw=1.2))
            val = "1" if m in minterms else ("X" if m in dontcares else "0")
            ax.text(c + 0.5, y + 0.5, val, ha="center", va="center", fontsize=16,
                    color="black" if val != "0" else "#888888")
            ax.text(c + 0.07, y + 0.82, str(m), fontsize=7, color="gray")

    # coloured group outlines (drawn per covered cell so wrap-around groups also show)
    for gi, (_, covered) in enumerate(groups):
        color = COLORS[gi % len(COLORS)]
        inset = min(0.06 + 0.04 * gi, 0.4)
        for m in covered:
            cx, cy = pos[m]
            ax.add_patch(patches.Rectangle((cx + inset, cy + inset), 1 - 2 * inset, 1 - 2 * inset,
                                           fill=True, alpha=0.15, fc=color, ec=color, lw=2))

    for c, cv in enumerate(cols):
        ax.text(c + 0.5, nrows + 0.15, format(cv, f"0{cbits}b"), ha="center", fontsize=10)
    for r, rv in enumerate(rows):
        ax.text(-0.15, nrows - 1 - r + 0.5, format(rv, f"0{rbits}b"), ha="right", va="center", fontsize=10)
    ax.text(-0.15, nrows + 0.15, f"{''.join(names[:rbits])} \\ {''.join(names[rbits:])}",
            ha="right", fontsize=10, fontweight="bold")
    ax.set_xlim(-1.2, ncols + 0.2)
    ax.set_ylim(-0.2, nrows + 0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


def run():
    st.header("K-Map Solver")
    n = st.selectbox("Number of variables", [2, 3, 4], index=2, key="km_n")
    names = ["A", "B", "C", "D"][:n]
    symbols = [Symbol(s) for s in names]
    total = list(range(2 ** n))

    default = [m for m in [1, 3, 5, 7] if m < 2 ** n]
    minterms = st.multiselect("Minterms (output = 1)", total, default=default, key=f"km_min{n}")
    free = [m for m in total if m not in minterms]
    dontcares = st.multiselect("Don't-care terms (X)", free, key=f"km_dc{n}")

    if not minterms:
        st.info("Select at least one minterm.")
        return

    sop = SOPform(symbols, minterms, dontcares)
    pos = POSform(symbols, minterms, dontcares)
    groups = groups_of(sop, symbols, n)

    c1, c2 = st.columns(2)
    c1.subheader("Minimal SOP")
    c1.code(f"F = {sop}")
    c2.subheader("Minimal POS")
    c2.code(f"F = {pos}")

    fig = draw_kmap(n, names, set(minterms), set(dontcares), groups)
    show(fig)

    st.subheader("Groups (prime implicants used)")
    for gi, (term, covered) in enumerate(groups):
        st.markdown(f"**Group {gi + 1}** (colour {gi + 1}): `{term}` covers cells {covered}")
    st.caption("Cells are numbered by minterm. Rows and columns follow Gray code so neighbouring cells differ by one bit.")
