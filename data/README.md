# Dataset

The primary data source is the State Data Agency's municipal public transport GPS position dataset on the Lithuanian Open Data Portal.

- Catalogue: https://data.gov.lt/datasets/3856/
- Resource: KlaipedaViesasisTransportas
- CSV download: https://get.data.gov.lt/datasets/gov/viesasis_transport/gps_duomenys/KlaipedaViesasisTransportas/:format/csv

The locally downloaded snapshot used for the coursework contained 7,347,211 records and 20 columns, with a reported size of approximately 2.03 GB. The portal may provide a different snapshot over time, so later downloads may differ.

Relevant fields include vehicle, trip and route identifiers, WGS84 latitude and longitude, measurement date and time, reported speed, heading and schedule deviation.

## Local setup

1. Download the Klaipėda CSV resource from the official portal.
2. Save it as `KlaipedaViesasisTransportas.csv`. The current coursework extraction script expects `C:\Downloads\KlaipedaViesasisTransportas.csv`; edit its input path if needed.
3. Run the scripts in the order documented in the root [README](../README.md).

The raw CSV and vehicle-level intermediate files are stored locally, not committed to this repository. Only the aggregate experimental comparison and figures are included in `results/`.

Further dataset details and preliminary quality checks are documented in [dataset_selection.md](../docs/dataset_selection.md).
