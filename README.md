# Automated Anomaly Detection and Threat Intelligence in Urban Logistics and Transport

## Project overview

This coursework investigates the use of unsupervised machine-learning methods to detect unusual movement patterns in historical public transport GPS data from Klaipėda, Lithuania, and discusses how these findings may support operational risk identification.

## Dataset

The primary dataset is the Klaipėda public transport GPS resource from the [Lithuanian Open Data Portal](https://data.gov.lt/datasets/3856/).

The downloaded CSV contains 7,347,211 observations. The coursework experiment uses 5,319 observations from 24 selected journey groups across four routes (9, 15, 17 and 115), covering 19 vehicles and 15 dates. Preprocessing produced 5,255 segments.

See [data/README.md](data/README.md) for download and local file setup instructions.

## Methods

- GPS trajectory reconstruction and movement feature extraction.
- Isolation Forest and DBSCAN using scikit-learn.
- Journey-level training, validation and test partitions.
- Evaluation using artificially injected speed discrepancies and irregular recording intervals, alongside predictions on unmodified test data.

## Running the coursework experiment

Install Python 3 and the dependencies:

```powershell
python -m pip install -r requirements.txt
```

The existing scripts use local Windows paths. Place the original CSV at `C:\Downloads\KlaipedaViesasisTransportas.csv`, or edit `INPUT_FILE` in the extraction script to match your local file. The scripts use `Path.home() / "Documents" / "Python" / "klaipeda_analysis"` for intermediate and output files. If you change that folder, update the corresponding constants consistently in all four scripts.

From the repository root, run these scripts in order:

```powershell
python src/preprocessing/extract_coursework_sample.py
python src/preprocessing/preprocess_coursework.py
python src/anomaly_detection/isolation_forest_vs_dbscan.py
python src/visualization/visualize_model_comparison.py
```

The extraction script scans the original CSV twice. The original dataset is not modified. The remaining scripts operate on the extracted sample or its derived files. Generated outputs are written to the configured local analysis folder rather than automatically to the repository's results folder.

## Experimental results

The held-out test set contained 1,159 segments, with 58 artificial anomalies introduced into a copy for controlled evaluation.

| Metric | Isolation Forest | DBSCAN |
| --- | ---: | ---: |
| Precision | 36.07% | 33.14% |
| Recall | 75.86% | 100.00% |
| F1-score | 48.89% | 49.79% |
| Flags on unmodified test data | 79 | 122 |
| Training time (s) | 0.3915 | 0.0760 |
| Prediction time (s) | 0.0343 | 0.0051 |

The results are from a single local experiment. Detection metrics refer to artificially injected anomalies, not independently verified incidents. Unmodified observations may themselves contain irregularities; GPS anomaly flags alone cannot establish security threats.

See [experimental results and figures](results/README.md) and [comparison CSV](results/coursework_model_comparison.csv).

## Repository structure

- `data/`: dataset source and local setup instructions.
- `docs/`: research question, dataset selection and reference collection.
- `src/preprocessing/`: preliminary dataset analysis, sample extraction and preprocessing.
- `src/anomaly_detection/`: preliminary Isolation Forest and coursework model comparison.
- `src/evaluation/`: preliminary speed-discrepancy inspection.
- `src/visualization/`: trajectory and model comparison plotting scripts.
- `results/`: recorded comparison results and figures.

The coursework implementation is exploratory and is intended as a foundation for subsequent bachelor thesis research.
