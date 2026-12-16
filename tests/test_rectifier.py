import numpy as np
import pytest

from modules.analog.rectifier_tool import simulate_rectifier
from utils import formulas as F


def test_ideal_half_wave_average():
    t, vs, vrect, vo = simulate_rectifier("Half-wave", 10, 50, vd=0.0)
    assert np.mean(vo) == pytest.approx(F.rectifier_theory(10, "Half-wave")["vdc"], rel=0.01)


def test_ideal_full_wave_average():
    t, vs, vrect, vo = simulate_rectifier("Full-wave (bridge)", 10, 50, vd=0.0)
    assert np.mean(vo) == pytest.approx(F.rectifier_theory(10, "Full-wave (bridge)")["vdc"], rel=0.01)


def test_filter_capacitor_reduces_ripple():
    n = 2000 * 6
    _, _, vrect, vo = simulate_rectifier("Full-wave (bridge)", 10, 50, vd=0.7, c=470e-6, r_load=1000)
    last = slice(-n // 6, None)
    assert np.ptp(vo[last]) < np.ptp(vrect[last])


def test_output_is_zero_when_input_is_below_diode_drop():
    _, _, _, vo = simulate_rectifier("Full-wave (bridge)", 1.0, 50, vd=0.7)   # needs > 1.4 V
    assert np.all(vo == 0)
