"""Diode rectifier simulator: half-wave / full-wave, optional filter capacitor."""
import numpy as np
import streamlit as st

from utils import formulas as F
from utils.plotting import new_fig, show, style_axis
from utils.validation import require_all_positive

KINDS = ["Half-wave", "Full-wave (bridge)"]
CYCLES = 6            # number of mains cycles simulated
POINTS_PER_CYCLE = 2000


def simulate_rectifier(kind, vm, f, vd=0.7, c=None, r_load=None,
                       cycles=CYCLES, pts_per_cycle=POINTS_PER_CYCLE):
    """Return (t, source, rectified, output). If c is given a filter capacitor is simulated."""
    t = np.linspace(0, cycles / f, cycles * pts_per_cycle, endpoint=False)
    vs = vm * np.sin(2 * np.pi * f * t)
    if kind.startswith("Half"):
        vrect = np.maximum(vs - vd, 0.0)
    else:
        vrect = np.maximum(np.abs(vs) - 2 * vd, 0.0)  # bridge: two diodes conduct at a time
    if c is None:
        return t, vs, vrect, vrect

    dt = t[1] - t[0]
    decay = np.exp(-dt / (r_load * c))
    vo = np.zeros_like(vrect)
    prev = 0.0
    for i, v in enumerate(vrect):
        prev = max(v, prev * decay)  # capacitor charges up to the peak, otherwise discharges through the load
        vo[i] = prev
    return t, vs, vrect, vo


def _plot(t, vs, vo, kind, use_cap):
    fig, ax = new_fig(figsize=(9, 4))
    ax.plot(t * 1000, vs, label="AC input", alpha=0.6)
    ax.plot(t * 1000, vo, label="Output", lw=2)
    ax.axhline(0, color="black", lw=0.6)
    style_axis(ax, f"{kind} rectifier" + (" with filter capacitor" if use_cap else ""), "Time (ms)", "Voltage (V)")
    ax.legend(loc="upper right")
    show(fig)


def run():
    st.header("Diode Rectifier Simulator")
    kind = st.radio("Rectifier type", KINDS, horizontal=True, key="rect_kind")

    c1, c2, c3 = st.columns(3)
    vm = c1.number_input("Input peak Vm (V)", min_value=0.5, value=10.0, format="%g", key="rect_vm")
    f = c2.number_input("Frequency (Hz)", min_value=1.0, value=50.0, format="%g", key="rect_f")
    vd = c3.number_input("Diode drop (V)", min_value=0.0, value=0.7, format="%g", key="rect_vd")

    use_cap = st.checkbox("Add filter capacitor", value=True, key="rect_cap")
    c_uf, r_load = None, None
    if use_cap:
        d1, d2 = st.columns(2)
        c_uf = d1.number_input("Capacitor (µF)", min_value=1.0, value=470.0, format="%g", key="rect_c")
        r_load = d2.number_input("Load resistor (Ω)", min_value=1.0, value=1000.0, format="%g", key="rect_rl")
        require_all_positive(C=c_uf, Rload=r_load)
    require_all_positive(Vm=vm, Frequency=f)

    t, vs, vrect, vo = simulate_rectifier(
        kind, vm, f, vd, None if c_uf is None else c_uf * 1e-6, r_load
    )

    # measure over the last two cycles (steady state)
    per_cycle = len(t) // CYCLES
    last_two = vo[-2 * per_cycle:]
    last_one = vo[-per_cycle:]
    vdc = float(np.mean(last_two))

    drops = vd if kind.startswith("Half") else 2 * vd
    if vdc <= 1e-9:
        st.warning(
            f"The output is zero: the {vm:g} V peak input never exceeds the {drops:g} V of diode drop "
            f"({'one diode' if kind.startswith('Half') else 'two diodes in a bridge'}). "
            "Increase Vm or reduce the diode drop."
        )
        _plot(t, vs, vo, kind, use_cap)
        return

    vac_rms = float(np.sqrt(np.mean((last_two - vdc) ** 2)))
    ripple_factor = vac_rms / vdc
    ripple_measured = float(last_one.max() - last_one.min())

    m1, m2, m3 = st.columns(3)
    m1.metric("Average output Vdc", f"{vdc:.4g} V")
    m2.metric("Ripple factor", f"{ripple_factor:.3g}")
    if use_cap:
        f_out = f if kind.startswith("Half") else 2 * f
        approx = F.ripple_pp(vdc / r_load, f_out, c_uf * 1e-6)
        m3.metric("Ripple (p-p)", f"{ripple_measured:.3g} V",
                  help=f"The simple formula I/(f·C) gives {approx:.3g} V. It is only accurate "
                       "when the ripple is below about 10% of Vdc.")
        st.latex(r"V_{r(pp)}\approx\frac{I_{load}}{f_{out}\,C}")
        st.caption("The measured ripple comes from the simulation; the formula is an approximation "
                   "that gets less accurate when the ripple is large.")
    else:
        th = F.rectifier_theory(vm, kind)
        m3.metric("Ideal Vdc (no diode drop)", f"{th['vdc']:.4g} V")
        st.latex(r"\text{Half-wave: } V_{dc}=\frac{V_m}{\pi} \qquad \text{Full-wave: } V_{dc}=\frac{2V_m}{\pi}")

    _plot(t, vs, vo, kind, use_cap)
