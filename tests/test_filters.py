import numpy as np
import pytest

from modules.analog.filters import compute_response
from utils import formulas as F


def test_lowpass_is_minus_3db_at_cutoff():
    R, C = 1000, 1e-6
    fc = F.cutoff_freq(R, C)
    H = compute_response("RC Low-pass", np.array([fc]), R, C, 0)[0]
    assert abs(H) == pytest.approx(1 / np.sqrt(2), rel=1e-6)
    assert np.degrees(np.angle(H)) == pytest.approx(-45, abs=1e-6)


def test_highpass_is_minus_3db_at_cutoff():
    R, C = 1000, 1e-6
    fc = F.cutoff_freq(R, C)
    H = compute_response("RC High-pass", np.array([fc]), R, C, 0)[0]
    assert abs(H) == pytest.approx(1 / np.sqrt(2), rel=1e-6)
    assert np.degrees(np.angle(H)) == pytest.approx(45, abs=1e-6)


def test_rlc_bandpass_peaks_at_resonance():
    R, L, C = 10, 10e-3, 1e-6
    f0 = F.resonant_freq(L, C)
    H = compute_response("Series RLC Band-pass", np.array([f0]), R, C, L)[0]
    assert abs(H) == pytest.approx(1.0, rel=1e-6)
    assert np.degrees(np.angle(H)) == pytest.approx(0, abs=1e-6)


@pytest.mark.parametrize("R", [1000, 10, 1, 0.1])        # Q = 0.1, 10, 100, 1000
def test_bode_grid_captures_the_resonance_peak_for_any_q(R):
    from modules.analog.filters import frequency_grid
    L, C = 10e-3, 1e-6
    f0, Q = F.resonant_freq(L, C), F.q_factor_series(R, L, C)
    f = frequency_grid(f0, 3, Q)
    mag_db = 20 * np.log10(np.abs(compute_response("Series RLC Band-pass", f, R, C, L)))
    assert mag_db.max() == pytest.approx(0.0, abs=1e-6)
    inside = f[mag_db >= -3.0103]
    lo, hi = F.rlc_band_edges(f0, Q)
    assert inside.min() == pytest.approx(lo, rel=0.01) and inside.max() == pytest.approx(hi, rel=0.01)
