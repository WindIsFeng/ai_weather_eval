# Forecast systems and data products

[Editable Word table](forecast_systems.docx) · [PDF](forecast_systems.pdf) · [LaTeX table](forecast_systems.tex)

The table covers the seven systems that supplied forecasts to the study. The
first five produced gridded forecasts. The two other products supplied cyclone
tracks and intensity estimates. Each reference in the table links to the
corresponding publication.

## Study configurations and sources

| System | Configuration identified in the study data | Model and product documentation |
| --- | --- | --- |
| Pangu-Weather | The 24-h network advanced the forecast at multiples of 24 h. The 6-h network supplied intervening steps. | [Bi et al. (2023)](https://doi.org/10.1038/s41586-023-06185-3) · [Huawei Cloud](https://www.huawei.com/en/news/2023/7/pangu-AI-model-nature-publish) |
| FengWu | `fengwu_v1.onnx` | [K. Chen et al. (2023), preprint](https://arxiv.org/abs/2304.02948) · [Shanghai AI Laboratory release](https://github.com/OpenEarthLab/ai-models-fengwu) |
| FuXi | `short.onnx` supplied leads through 120 h. For the 59 cases extending to 126 h, `medium.onnx` supplied the final step. | [L. Chen et al. (2023)](https://doi.org/10.1038/s41612-023-00512-1) |
| GraphCast | `GraphCast_operational`, the 0.25° checkpoint with 13 pressure levels and precipitation as an output only | [Lam et al. (2023)](https://doi.org/10.1126/science.adi2336) · [Google DeepMind checkpoints](https://github.com/google-deepmind/weathernext/blob/main/docs/weathernext1_graph/README.md) |
| Aurora | `aurora-0.25-pretrained.ckpt`, revision `0be7e57c685dac86b78c4a19a3ab149d13c6a3dd` | [Bodnar et al. (2025)](https://doi.org/10.1038/s41586-025-09005-y) · [Microsoft model catalogue](https://microsoft.github.io/aurora/models.html) |
| IFS HRES | The European Centre for Medium-Range Weather Forecasts (ECMWF) encodes a single high-resolution forecast as member 52 in these cyclone BUFR files. The 137 vertical levels are hybrid model levels. | [Lang et al. (2023)](https://doi.org/10.21957/slk503fs2i) · [IFS configuration](https://confluence.ecmwf.int/spaces/FCST/pages/246483247/Implementation%2Bof%2BIFS%2BCycle%2B48r1) · [BUFR convention](https://confluence.ecmwf.int/spaces/FCST/pages/177485373/New%2BTropical%2BCyclone%2BWind%2BRadii%2Bproduct) |
| WeatherNext Cyclones | Weather Lab `FNV3P2` paired tracks. Members have sample IDs 0–49. The separate ensemble mean has ID −1. The CSV files do not identify the checkpoint for each year. The 0.25° grid and 13 pressure levels describe the model in the publication. | [Alet et al. (2026)](https://doi.org/10.1038/s41586-026-10953-2) · [Google Weather Lab historical tracks](https://developers.google.com/weathernext/guides/weatherlab) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) |

## Samples and verification

- **Deterministic AI.** The [experiment](../../configs/experiments/global_landfall_2022_2024.yaml)
  and [frozen forecast plan](../../data/handoffs/README.md) specify 114 coastal
  events in 2022–2024 with nominal leads of 24, 48, 72, 96 and 120 h.
  Each system supplied 570 forecasts. The [tracker](../typhoon_tracking_2026-10-21.md)
  had an observed starting position for 470 of those cases per model.
  The [file audit](../inference_data_integrity_2026-10-20.md) and
  [Pangu-Weather recheck](../pangu_integrity_recheck_2026-10-20.md) document
  the six-hourly NetCDF fields. The grid spacing is 0.25° in both directions.
  Aurora has 720 × 1440 grid points, ending at 89.75° S. The other models
  have 721 × 1440, ending at 90° S.
- **Physics-based forecast.** The [IFS matching report](../ifs_bufr_cohort_overlap_2026-10-01.md)
  counts 284 cases with a matching initialization and a track point at the
  event time or two valid points bracketing it within a six-hour interval.
  The count comes from `forecast_available` in the
  [case table](../../data/catalogs/ifs_case_overlap_2026-10-01.csv).
- **Probabilistic AI.** The [archive](../../data/manifests/wnc_weatherlab_2023_2024.md)
  contains 2,924 initialization cycles in 2023–2024. The
  [global evaluation](../wnc_2023_2024_best_track.md) used existing tropical
  and subtropical storms. A full set of 50 members was required for
  probabilistic scores. These scores apply to a different sample from the
  2022–2024 coastal cases.

### Weather Hub run identifiers

The five runs used the [same case file](../../data/handoffs/weather_hub_cases_2022_2024_v2026-09-22.csv).
The archived `effective-config.yaml` files identify the inputs and model
settings. Per-case manifests and `step-timing.csv` files record the networks
used at each forecast step.

| System | Job ID |
| --- | --- |
| Pangu-Weather | `d19f65b6-1f3b-4cac-9392-363a82cf8c15` |
| FengWu | `6c18cbef-4025-475b-86cf-933aa5e67b1c` |
| FuXi | `c637c162-cf26-48a4-85cf-5668412de678` |
| GraphCast | `672e1330-75aa-4f88-9f10-d4d8887bd3f3` |
| Aurora | `ff75f3d0-8f21-4870-8184-791b5965258f` |

## LaTeX use

Load `booktabs`, `graphicx` and `hyperref` in the preamble. Insert
`\input{reports/tables/forecast_systems.tex}` from the repository root.
The table spans both columns in a two-column manuscript. LaTeX assigns its
number automatically. Use `\ref{tab:forecast-systems}` for cross-references.
