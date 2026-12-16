"""Pure ECE formula functions (no Streamlit code here, so they are easy to test)."""
import numpy as np
from scipy.special import erfc

C_LIGHT = 3e8  # speed of light, m/s


# ---------------------------------------------------------------- basic circuits
def series(*resistors):
    """R_eq = R1 + R2 + ..."""
    return float(sum(resistors))


def parallel(*resistors):
    """1/R_eq = 1/R1 + 1/R2 + ..."""
    r = np.array(resistors, dtype=float)
    return float(1.0 / np.sum(1.0 / r))


def voltage_divider(vin, r1, r2):
    """Vout = Vin * R2 / (R1 + R2)"""
    return vin * r2 / (r1 + r2)


# ---------------------------------------------------------------- filters
def omega(f):
    """Angular frequency w = 2*pi*f"""
    return 2 * np.pi * np.asarray(f, dtype=float)


def cutoff_freq(R, C):
    """fc = 1 / (2*pi*R*C)"""
    return 1.0 / (2 * np.pi * R * C)


def time_constant(R, C):
    """tau = R*C"""
    return R * C


def resonant_freq(L, C):
    """f0 = 1 / (2*pi*sqrt(L*C))"""
    return 1.0 / (2 * np.pi * np.sqrt(L * C))


def q_factor_series(R, L, C):
    """Q = (1/R) * sqrt(L/C) for a series RLC circuit"""
    return (1.0 / R) * np.sqrt(L / C)


def bandwidth(f0, Q):
    """BW = f0 / Q"""
    return f0 / Q


def rlc_band_edges(f0, Q):
    """Exact -3 dB edges of the series RLC band-pass: f0 * (sqrt(1 + 1/(4Q^2)) -/+ 1/(2Q))."""
    root = np.sqrt(1.0 + 1.0 / (4.0 * Q ** 2))
    return f0 * (root - 1.0 / (2.0 * Q)), f0 * (root + 1.0 / (2.0 * Q))


def rc_lowpass_h(f, R, C):
    """H(jw) = 1 / (1 + jwRC)"""
    w = omega(f)
    return 1.0 / (1.0 + 1j * w * R * C)


def rc_highpass_h(f, R, C):
    """H(jw) = jwRC / (1 + jwRC)"""
    w = omega(f)
    return (1j * w * R * C) / (1.0 + 1j * w * R * C)


def rlc_bandpass_h(f, R, L, C):
    """Series RLC, output across R: H(jw) = R / (R + jwL + 1/(jwC))"""
    w = omega(f)
    return R / (R + 1j * w * L + 1.0 / (1j * w * C))


# ---------------------------------------------------------------- decibels and units
def to_db(ratio, kind="voltage"):
    """20*log10 for voltage/current ratios, 10*log10 for power ratios."""
    k = 20.0 if kind == "voltage" else 10.0
    return k * np.log10(np.asarray(ratio, dtype=float))


def from_db(db, kind="voltage"):
    k = 20.0 if kind == "voltage" else 10.0
    return 10.0 ** (np.asarray(db, dtype=float) / k)


def mw_to_dbm(p_mw):
    """dBm = 10*log10(P / 1 mW)"""
    return 10.0 * np.log10(p_mw)


def dbm_to_mw(dbm):
    """P(mW) = 10^(dBm/10)"""
    return np.power(10.0, np.asarray(dbm, dtype=float) / 10.0)


def wavelength(f, velocity=C_LIGHT):
    """lambda = v / f"""
    return velocity / f


def frequency_from_wavelength(lam, velocity=C_LIGHT):
    return velocity / lam


# ---------------------------------------------------------------- signals
def nyquist_rate(f_max):
    """Minimum sampling rate = 2 * f_max"""
    return 2.0 * f_max


def alias_frequency(f, fs):
    """Apparent frequency after sampling: |f - k*fs| with k the nearest integer."""
    return float(abs(f - np.round(f / fs) * fs))


def single_sided_spectrum(x, fs, use_hann=False):
    """Return (frequencies, amplitudes) of a real signal's single-sided spectrum."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    w = np.hanning(n) if use_hann else np.ones(n)
    X = np.fft.rfft(x * w)
    amp = 2.0 * np.abs(X) / np.sum(w)
    amp[0] /= 2.0  # the DC bin is not doubled
    if n % 2 == 0:
        amp[-1] /= 2.0  # neither is the Nyquist bin (exists only for an even number of samples)
    freqs = np.fft.rfftfreq(n, 1.0 / fs)
    return freqs, amp


# ---------------------------------------------------------------- rectifiers
def rectifier_theory(vm, kind):
    """Ideal (no diode drop, no filter) DC and RMS output for peak input vm."""
    if kind.startswith("Half"):
        vdc, vrms = vm / np.pi, vm / 2.0
    else:
        vdc, vrms = 2.0 * vm / np.pi, vm / np.sqrt(2.0)
    ripple_factor = float(np.sqrt((vrms / vdc) ** 2 - 1.0))
    return {"vdc": float(vdc), "vrms": float(vrms), "ripple_factor": ripple_factor}


def ripple_pp(i_load, f_out, C):
    """Approximate peak-to-peak ripple with filter capacitor: Vr = I / (f_out * C)"""
    return i_load / (f_out * C)


# ---------------------------------------------------------------- op-amps
def inverting_gain(rf, rin):
    return -rf / rin


def noninverting_gain(rf, rin):
    return 1.0 + rf / rin


# ---------------------------------------------------------------- communication
def snr_db_to_linear(db):
    return 10.0 ** (db / 10.0)


def noise_sigma(snr_linear):
    """Noise std-dev per axis for unit average symbol power: sqrt(1 / (2*SNR))"""
    return float(np.sqrt(1.0 / (2.0 * snr_linear)))


def bpsk_ber(snr_linear):
    """BER = 0.5 * erfc(sqrt(Eb/N0)); for BPSK Eb/N0 equals the symbol SNR."""
    return float(0.5 * erfc(np.sqrt(snr_linear)))


def q_function(x):
    """Gaussian tail probability Q(x) = 0.5 * erfc(x / sqrt(2))"""
    return 0.5 * erfc(np.asarray(x, dtype=float) / np.sqrt(2.0))


def theoretical_ser(scheme, snr_linear):
    """Theoretical symbol error rate for unit-power constellations in AWGN (snr = Es/N0).

    BPSK, QPSK and square M-QAM are exact for the nearest-point decision rule used here;
    8-PSK uses the standard high-SNR approximation 2*Q(sqrt(2*snr)*sin(pi/8)).
    """
    if scheme == "BPSK":
        return float(q_function(np.sqrt(2.0 * snr_linear)))
    if scheme == "QPSK":
        p = q_function(np.sqrt(snr_linear))
        return float(1.0 - (1.0 - p) ** 2)
    if scheme == "8-PSK":
        return float(min(1.0, 2.0 * q_function(np.sqrt(2.0 * snr_linear) * np.sin(np.pi / 8))))
    if scheme.endswith("-QAM"):
        m = int(scheme.split("-")[0])
        pe = 2.0 * (1.0 - 1.0 / np.sqrt(m)) * q_function(np.sqrt(3.0 * snr_linear / (m - 1)))
        return float(1.0 - (1.0 - pe) ** 2)
    raise ValueError(f"Unknown modulation scheme: {scheme}")


# ---------------------------------------------------------------- power
def battery_runtime_hours(capacity_mah, load_ma, efficiency=1.0, dod=1.0):
    """Runtime (h) = capacity(mAh) * efficiency * DoD / load current(mA)"""
    return capacity_mah * efficiency * dod / load_ma
