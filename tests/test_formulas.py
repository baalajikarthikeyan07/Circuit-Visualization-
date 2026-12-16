import numpy as np
import pytest

from utils import formulas as F


def test_cutoff_frequency():
    assert F.cutoff_freq(1000, 1e-6) == pytest.approx(159.15, abs=0.01)


def test_series_parallel_divider():
    assert F.series(100, 220, 470) == 790
    assert F.parallel(1000, 1000) == pytest.approx(500)
    assert F.voltage_divider(12, 1000, 2000) == pytest.approx(8.0)


def test_resonance_and_q():
    assert F.resonant_freq(10e-3, 1e-6) == pytest.approx(1591.55, abs=0.01)
    assert F.q_factor_series(10, 10e-3, 1e-6) == pytest.approx(10.0)
    assert F.bandwidth(1591.55, 10) == pytest.approx(159.155, abs=0.01)


def test_decibels():
    assert float(F.to_db(10, "voltage")) == pytest.approx(20)
    assert float(F.to_db(100, "power")) == pytest.approx(20)
    assert float(F.from_db(20, "voltage")) == pytest.approx(10)
    assert F.mw_to_dbm(1) == pytest.approx(0)
    assert F.dbm_to_mw(30) == pytest.approx(1000)


def test_wavelength():
    assert F.wavelength(100e6) == pytest.approx(3.0)


def test_alias_frequency():
    assert F.alias_frequency(900, 1000) == pytest.approx(100)
    assert F.alias_frequency(10, 1000) == pytest.approx(10)
    assert F.nyquist_rate(50) == 100


def test_battery_runtime():
    assert F.battery_runtime_hours(2000, 200, 0.85) == pytest.approx(8.5)


def test_rectifier_theory():
    half = F.rectifier_theory(10, "Half-wave")
    full = F.rectifier_theory(10, "Full-wave (bridge)")
    assert half["vdc"] == pytest.approx(10 / np.pi)
    assert full["vdc"] == pytest.approx(20 / np.pi)
    assert half["ripple_factor"] == pytest.approx(1.21, abs=0.01)
    assert full["ripple_factor"] == pytest.approx(0.483, abs=0.01)


def test_op_amp_gains():
    assert F.inverting_gain(10000, 1000) == pytest.approx(-10)
    assert F.noninverting_gain(9000, 1000) == pytest.approx(10)


def test_spectrum_peak_amplitude_and_frequency():
    fs, n = 1000, 1000
    t = np.arange(n) / fs
    x = 2.0 * np.sin(2 * np.pi * 50 * t)
    freqs, amps = F.single_sided_spectrum(x, fs)
    peak = np.argmax(amps)
    assert freqs[peak] == pytest.approx(50)
    assert amps[peak] == pytest.approx(2.0, abs=0.01)


def test_bpsk_ber_and_noise():
    assert F.bpsk_ber(0.0) == pytest.approx(0.5)
    assert F.bpsk_ber(F.snr_db_to_linear(10)) == pytest.approx(3.87e-6, rel=0.05)
    assert F.noise_sigma(0.5) == pytest.approx(1.0)


def test_dbm_to_mw_never_overflows():
    assert np.isfinite(F.dbm_to_mw(300.0))
    assert F.dbm_to_mw(-300.0) > 0


def test_spectrum_nyquist_bin_is_not_doubled():
    n = 100
    x = np.cos(np.pi * np.arange(n))          # a tone exactly at fs/2
    freqs, amps = F.single_sided_spectrum(x, fs=1000)
    assert freqs[-1] == pytest.approx(500)
    assert amps[-1] == pytest.approx(1.0)


def test_rlc_band_edges_match_half_power_points():
    f0, Q = 1591.55, 10.0
    lo, hi = F.rlc_band_edges(f0, Q)
    assert hi - lo == pytest.approx(f0 / Q, rel=1e-9)
    assert lo * hi == pytest.approx(f0 ** 2, rel=1e-9)     # geometric mean of the edges is f0


@pytest.mark.parametrize("scheme, snr_db", [("BPSK", 6), ("QPSK", 8), ("16-QAM", 16), ("64-QAM", 22), ("8-PSK", 14)])
def test_simulated_ser_matches_theory(scheme, snr_db):
    from modules.communication.constellation_viewer import constellation, simulate
    n = 200_000
    _, ser = simulate(constellation(scheme), snr_db, n, seed=5)
    theory = F.theoretical_ser(scheme, F.snr_db_to_linear(snr_db))
    # 5 standard deviations of a binomial error count; 8-PSK theory is itself an approximation (+5%)
    tolerance = 5 * np.sqrt(theory * (1 - theory) / n) + (0.05 * theory if scheme == "8-PSK" else 0)
    assert abs(ser - theory) < tolerance


def test_theoretical_ser_rejects_unknown_scheme():
    with pytest.raises(ValueError):
        F.theoretical_ser("FOO", 10.0)
