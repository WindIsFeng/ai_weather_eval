# AI Weather Evaluation

This project evaluates how well AI weather models, including Pangu-Weather,
FengWu, FuXi, GraphCast, and Aurora, predict global tropical-cyclone events
with potential coastal wind exposure during 2022–2024. A qualifying event has
IBTrACS `USA_WIND` of at least 64 kt within the coastal-contact episode or six
hours on either side; this one-minute-wind threshold defines the study's
"severe tropical cyclone" sample.

This repository contains coastal-case selection and QC, forecast-case planning,
model-output adapters, IFS/WeatherNext track processing, and a parallel cyclone
tracker for the five models' Weather Hub NetCDF forecasts. Model inference is
managed outside this repository.

## Research Scope

- **Cases:** Coastal-contact episodes whose IBTrACS `USA_WIND` reaches at least
  64 kt within six hours of the episode. The primary sample includes coastline
  crossings and non-crossing storms whose 50 or 64 kt wind radii reach land.
- **Events:** Coastal contacts separated by more than six hours are distinct
  events. Storm identity is always the IBTrACS `SID`, never name or year, and
  statistical uncertainty is clustered by `SID`.
- **Distance:** Track-to-coast distance and crossings are computed directly
  against fixed GSHHG coastlines with WGS84 ellipsoidal geodesics. IBTrACS
  `DIST2LAND` and `LANDFALL` are not used. GSHHG land polygons classify every
  track point as land or sea and distinguish landfall from coastal exit.
- **Initializations:** Standard six-hourly forecast cycles near 24, 48, 72, 96,
  and 120 hours before the first observed landfall in an episode, or before
  closest coastal approach for episodes without landfall.
- **Metrics:** Track, ERA5-referenced gridded wind and pressure, landfall time
  and location for landfall events, and core dynamical fields.
- **Fields:** Mean sea-level pressure, 10 m winds, 500 hPa geopotential height,
  and 850/200 hPa winds. Precipitation is excluded from the initial version.

See [docs/methodology.md](docs/methodology.md) for the detailed methodology.

The frozen 2022–2024 main-track A+B cohort contains 114 quality-checked coastal
episodes from 83 storms. Its versioned event table, forecast-case plan, and
case-level QC audit are in [data/catalogs/](data/catalogs/README.md); source
revision and limitations are recorded in the
[release note](docs/coastal_catalog_release_2026-09-22.md).
The [Weather Hub handoff](data/handoffs/README.md) provides a ready-to-run
570-case CSV for the five model inference projects, plus a case-to-event index.

The uploaded 2021–2025 IFS BUFR tracks are organized and decoded through
[`scripts/extract_ifs_bufr.py`](scripts/extract_ifs_bufr.py). The frozen cohort
has 284 usable planned IFS cases from 99 events; the matching definitions and
coverage audit are in the
[IFS overlap summary](reports/ifs_bufr_cohort_overlap_2026-10-01.md).
See [docs/ifs_bufr.md](docs/ifs_bufr.md) for reconstruction and the shared data layout.

## Getting Started

All project work must use the existing `ai-weather-eval` Conda environment,
which is fixed to Python 3.12. Project dependencies are not installed in bulk;
install packages with pip inside this environment only when a task requires
them. Do not use the system Python, the Conda `base` environment, uv, or another
project virtual environment.

For interactive development:

```bash
conda activate ai-weather-eval
python --version
```

For scripts and automated tasks, specify the environment explicitly:

```bash
conda run --name ai-weather-eval python <script.py>
conda run --name ai-weather-eval python -m pytest
```

Install dependencies only when needed:

```bash
conda run --name ai-weather-eval python -m pip install <package>
```

Install the local package in editable mode when the project CLI is needed:

```bash
conda run --name ai-weather-eval python -m pip install --editable .
export AI_WEATHER_EVAL_DATA=/path/to/ai_weather_eval_data
conda run --name ai-weather-eval weather-eval config check \
  --config configs/experiments/global_landfall_2022_2024.yaml
conda run --name ai-weather-eval weather-eval catalog build \
  --config configs/experiments/global_landfall_2022_2024.yaml \
  --output-dir outputs/coastal_catalog_my_run
conda run --name ai-weather-eval weather-eval catalog plan \
  --config configs/experiments/global_landfall_2022_2024.yaml \
  --cases-file data/catalogs/coastal_impact_events_2022_2024_v2026-09-22.csv \
  --output outputs/coastal_catalog_my_run/forecast_cases.csv
conda run --name ai-weather-eval weather-eval --help
```

The `environment.yml` file records only the environment name, Python 3.12, and
pip. Python dependency declarations remain in `pyproject.toml`, but packages
are installed only as required by the current development task.

Extract all five models' cyclone paths using the frozen initialization positions:

```bash
conda run --name ai-weather-eval weather-eval track \
  --root /mnt/usb \
  --workers 4 \
  --output /scratch/hufeng/ai_weather_eval/outputs/typhoon_tracks
```

The [tracker guide](docs/typhoon_tracking.md) explains selection, strict resume,
parallel benchmarking, output fields, and the Pangu-inspired method. Forecast
fields are read from local windows on each model's native grid; input files are
opened read-only. The frozen 570-case plan has 470 exact IBTrACS initialization
positions and 100 `no_seed` cases per model, all retained in the outputs.
The [full-run report](reports/typhoon_tracking_2026-10-21.md) records coverage,
validation, and the measured worker-count selection.

The CLI supports configuration checks, coastal-catalog construction,
forecast-case planning, and seeded cyclone tracking. IFS extraction, WeatherNext
evaluation, catalog QC, and the Weather Hub handoff use the scripts in `scripts/`.
General gridded verification and cross-model comparisons remain future work.

## Repository Layout

- `configs/`: Dataset, model, experiment, and path configuration.
- `data/`: Shared `raw/` and `interim/` stores, frozen sources, manifests,
  final catalogs, inference handoffs, and compact test samples.
- `src/ai_weather_eval/`: Catalog, adapter, metric, preprocessing, and tracker code.
- `scripts/`: Download, reconstruction, QC, handoff, and evaluation entry points.
- `docs/`: Methodology, data definitions, and dataset-specific instructions.
- `tests/`: Unit tests, integration tests, and compact fixtures.
- `notebooks/`: Exploration, manual quality control, and artifact review; core
  workflow logic does not belong here.
- `outputs/`: Current generated results excluded from Git; remove superseded runs
  after confirming the final version.
- [`references/`](references/README.md): Manuscript reading list with links to local PDFs.
- `reports/`: Reviewed publication figures and tables that may be versioned.

## External Data

Set `AI_WEATHER_EVAL_DATA` to the root of the external data store. The
recommended layout is documented in [data/README.md](data/README.md). Do not
commit full NetCDF, GRIB, or Zarr datasets to this repository.
