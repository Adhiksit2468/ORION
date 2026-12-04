# Data and reproduction notes

## Data

- The example light curve is TIC 455737331, TESS Sector 17, from the SPOC pipeline. I downloaded the FITS from [MAST](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2019279210107-s0017-0000000455737331-0161-s_lc.fits).
- The example JSON reports contain the original measurements and generation timestamps. The Sector 55 report does not include signal vetting.
- The nine aggregate CSV tables contain results from the original experiments. The adaptive recovery graph uses the paired recovery summary.
- The classifier training table, `data/phase2/processed/phase2_physical_evidence.csv`, contains 59 unique TICs: 20 eclipsing binaries, 20 Delta Scuti stars and 19 planet-labelled targets. The three classifier input columns have no missing values.

## Reproducing the results

Download and extract the [complete project archive](ORION_final.zip) to access the example FITS and classifier training table. Follow the setup instructions in the [README](README.md).

Reproducing the historical experiments from scratch requires the original trial CSVs, target catalogues, processed light curves, feature tables, acquisition logs and experiment drivers. In particular, `batch_experiment.py` and `phase1_final_validation.py` are not included, so the multistar experiment cannot be reproduced from this repository alone. The Kepler-10 diagnostic uses a targeted period search rather than a blind search; its reference ephemeris still needs source verification.

Python syntax and classifier fitting have been checked. Full application runtime verification and independent reproduction of the historical benchmarks remain outstanding.

The release includes the baseline and adaptive search, candidate diagnostics, classifier, aggregate results and selected original reports. No software license has been selected.
