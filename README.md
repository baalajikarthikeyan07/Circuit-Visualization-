# ⚡ Circuit and Waveform Visualizer

An interactive web toolbox for ECE students, built with **Python + Streamlit**.
13 tools across analog, signals, digital, communication and power topics. Change an input and the graph updates instantly.

![Bode plot](screenshots/bode.png)

## Tools

| Category | Tool | What it does |
|---|---|---|
| Analog | Resistor Calculator | Series/parallel, voltage divider, Ohm's law |
| Analog | RC/RLC Filters | Bode plot (magnitude + phase), cutoff, resonance, Q, bandwidth |
| Analog | Op-Amp Calculator | Inverting, non-inverting, summing, difference, integrator, with clipping at the supply rails |
| Analog | Diode Rectifier | Half/full-wave with filter capacitor, ripple factor and ripple voltage |
| Signals | FFT Analyzer | Sine/square/triangle/two-tone + noise, spectrum, peak detection, Hann window |
| Signals | Sampling and Aliasing | Nyquist demo with the alias frequency drawn |
| Signals | Convolution | Step-by-step flip-and-slide visualization |
| Digital | Boolean Simplifier | SOP/POS simplification, truth table, equivalence check |
| Digital | K-Map Solver | 2-4 variable K-map with coloured groups and don't-cares |
| Digital | Logic Gate Drawer | Expression to gate-level diagram (original and simplified) |
| Communication | Constellation Viewer | BPSK, QPSK, 8-PSK, 16-QAM, 64-QAM with an SNR slider and symbol error rate |
| Power | Battery Runtime | Runtime from capacity, load, efficiency and depth of discharge |
| Utilities | Unit Converter | dB, dBm/dBW, frequency ↔ wavelength, SI prefixes |

## Run it locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests (about 70 checks: formulas against known answers, filters, Boolean parser, rectifier,
error-rate simulation against theory, regression tests, and a smoke test that opens every tool):

```bash
pytest
```

## Boolean expression notation

Used by the Boolean Simplifier and the Logic Gate Drawer.

| Meaning | You can type |
|---|---|
| Variables | single letters `A` to `Z` (up to 6 different ones) |
| AND | `&`   `*`   `.`   `AND` |
| OR | `\|`   `+`   `OR` |
| NOT | `~`   `!`   `NOT`   or a prime: `A'`, `(A+B)'` |
| XOR | `^`   `XOR` |
| Constants | `0` and `1` |

Examples: `A & B | ~A & C`, `(A+B)'`, `A.B + A'.B'`, `A XOR B`.
Write `A & B`, not `AB` (implicit AND is not supported).

## Notes on accuracy

- The rectifier ripple formula `Vr = I / (f·C)` is an approximation that is only accurate when the ripple is below about 10% of Vdc. The tool shows the simulated ripple as the main value.
- Op-amps are treated as ideal (infinite gain, output limited only by the supply rails).
- Constellation SNR means Es/N0. The tool shows the simulated symbol error rate next to the theoretical one.
- FFT noise uses a fixed random seed so results are repeatable.

## Deploy for free

1. Push this folder to a GitHub repository.
2. Go to <https://share.streamlit.io>, sign in with GitHub, click **New app**.
3. Choose your repo, branch `main`, main file `app.py`, then **Deploy**.

## Project structure

```
app.py              entry point: sidebar + tool routing
modules/            the 13 tools, grouped by area (each file has a run() function)
utils/formulas.py   all ECE formulas as small, tested functions
utils/boolean_parser.py  safe parser for typed Boolean expressions
utils/plotting.py, validation.py   shared helpers
tests/              pytest checks against known answers
screenshots/        images for this README
```

## Adding a new tool

1. Create `modules/<category>/my_tool.py` with a `run()` function that draws the page.
2. Import it in `app.py` and add one line to the `TOOLS` dictionary.

## Key formulas used

| Topic | Formula |
|---|---|
| RC cutoff | fc = 1 / (2πRC) |
| RLC resonance / Q | f0 = 1 / (2π√(LC)),  Q = (1/R)·√(L/C) |
| Op-amp gain | inverting −Rf/Rin, non-inverting 1 + Rf/Rin |
| Rectifier | half-wave Vdc = Vm/π, full-wave Vdc = 2Vm/π, ripple Vr ≈ I/(f·C) |
| Sampling | fs ≥ 2·fmax,  alias = \|f − k·fs\| |
| FFT | fk = k·fs/N,  Δf = fs/N |
| dB | 10·log10(P2/P1) = 20·log10(V2/V1) |
| Battery | runtime = capacity × efficiency × DoD / load current |

## Tech stack

Python, NumPy, SciPy, Matplotlib, SymPy, Schemdraw, Pandas, Streamlit, pytest.
