# ORION

**Exoplanet transit detection and astrophysical signal vetting**

ORION is an experimental Python and Streamlit workstation for exploring real TESS stellar light curves. The project grew out of two questions: can weak planetary transits be recovered in noisy stellar data without increasing false alarms, and can physical evidence help distinguish transit-like signals from stellar variability and eclipsing binaries?

This repository presents the ORION v1.0 workstation, its source code and recorded experiments.

[Download the complete ORION v1.0 source, data and results (ZIP)](ORION_final.zip). Extract the archive to access the full project directory.

## How it works

| Stage | Method |
| --- | --- |
| Data input | TESS SPOC FITS or quality-filtered CSV; finite-value filtering and median normalization |
| Periodic search | Error-weighted Box Least Squares (BLS), 0.5–13 days; trial durations 0.5–5 hours |
| Candidate inspection | Top five BLS peaks, phase-folded and chronological views, individual event depths, secondary windows and odd/even comparison |
| Adaptive branch | Lomb–Scargle search in 5–24 cycles/day, robust sinusoidal fitting and selective subtraction of up to three components; baseline preserved |
| Signal vetting | Three-feature logistic regression with an abstention threshold of 0.65; screens catalogue classes, not confirmed planetary signals |
| Output | Interactive plots, candidate CSV exports, and timestamped JSON analysis reports |

## Experimental results

### Recovering weak signals

The baseline was evaluated on 500 injections across ten stars at a fixed period of three days and duration of three hours. The injected signal appeared among the top five BLS candidates in **104/500 trials (20.8%)**. This exposed a limitation: candidate reranking cannot recover a signal absent from the initial shortlist.

In a separate 50-trial paired experiment on TIC 408906554, selective oscillation subtraction increased top-five recovery from **0/50 to 26/50**, and top-one recovery from 0/50 to 22/50. At 200 and 300 ppm, neither branch recovered a signal. Both branches recorded 6 false alarms per 100 preserved-oscillation controls in the corresponding control experiment (95% Wilson interval 2.8–12.5% each). Identical observed counts do not establish equivalent false-alarm rates.

![Top-five recovery by injected depth](adaptive-recovery.png)

### Screening astrophysical signals

On a fresh 29-target evaluation, the three-feature Model B correctly classified **20/29 (69.0%)**; an experimental physical-feature model classified 18/29. At the operational threshold of 0.65, Model B accepted 18 targets, classified 15 correctly and abstained on 11. Accuracy among accepted cases was 83.3%, not overall accuracy or calibrated confidence. The evaluation informed model selection; a further untouched test is needed.

The underlying aggregate tables are in [the experimental audit](experimental-audit.txt) and the `data/processed/` and `data/phase2/processed/` directories inside the downloadable project archive. The original 59-star training feature table is included at `data/phase2/processed/phase2_physical_evidence.csv`. Historical per-trial records are not included in this release.

### A single-event case study

In a TESS Sector 17 light curve of TIC 455737331, all five highest-ranked BLS candidates were associated with a dip near BTJD 1780.72, despite proposing periods from 5.30 to 11.31 days. Local event depths were approximately 681–702 ppm. Repeatability was weak; no orbital period or planet was established. This illustrates a limitation of strictly periodic searches and motivates independent single-event detection in a future version. See the [original exported report](TIC455737331-sector17.json).

## Run locally

Download and extract `ORION_final.zip` first. The standalone `app.py` on GitHub is for inspection; the complete project archive contains its required modules and data. Python 3.12 is recommended. From the extracted project root:

```bash
python -m venv .venv
```

Activate the environment (Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`), then:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

1. Open **Data Input** and load the included TESS FITS or upload a light curve. CSV requires `time_btjd`, `flux`, `flux_err` with flux and error in consistent units.
2. Run **Transit Detection** and inspect a candidate. Optionally run the adaptive branch.
3. Open **Experimental Validation** for recorded benchmarks and **Analysis Report** to export results.
4. Open **Signal Vetting** to fit the original three-feature classifier from the included 59-star feature table and screen the active light curve. Scores below 0.65 are rejected by the abstention policy.

Dependency versions are unpinned. Python syntax and classifier fitting have been checked for this release. A full runtime test and independent reproduction of the historical experiments remain outstanding.

## Project archive guide

- `app.py`, `app/`: Streamlit workstation, candidate analysis, visualizations and report export.
- `src/`: preprocessing, baseline search, adaptive extraction and experimental physical ranking.
- `experiments/`: research scripts and early diagnostics; some require additional original project files and datasets.
- `data/`: one public TESS example FITS and recorded aggregate validation tables.
- `examples/reports/`: original exported reports, including unsuccessful and inconclusive cases.
- `docs/`: experimental audit, integration notes and reproduction requirements.

## Limitations and attribution

BLS ranks candidate signals, not planets. Stellar variability, instrumental effects, contamination, irregular or isolated transits and periods outside the search range can produce missed detections or false candidates. The adaptive method was evaluated on limited data; the classifier uses catalogue labels and uncalibrated scores. No new exoplanet is claimed.

The included FITS is TESS SPOC data distributed by the Mikulski Archive for Space Telescopes (MAST). The workstation builds on Lightkurve, Astropy, SciPy, NumPy, pandas, scikit-learn, Plotly and Streamlit.

Development used AI-assisted coding and debugging, including substantial code generation. I designed the experiments, made the major decisions in running the pilot tests across different stars, and interpreted the results of the weak-signal injection tests.

See [data and reproduction notes](reproducibility.md).
