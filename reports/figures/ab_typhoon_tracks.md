# Coastal tropical cyclones, 2022–2024

## Manuscript caption

Global best tracks of the 83 tropical cyclones associated with 114 coastal
events during 2022–2024. Track color indicates the 1-min maximum sustained
wind speed (kt) from IBTrACS v04r01. Tracks are shown only where wind
estimates are available. Filled circles mark the first landfall in each of 85 events.
Open diamonds mark the storm center at its closest approach to the coast
in the 29 events without landfall. A storm can contribute multiple events.
Nearby symbols may overlap.

## Data and rendering

The [frozen A+B catalog](../../data/catalogs/coastal_impact_events_2022_2024_v2026-09-22.csv)
defines the sample. Each event reached 64 kt during coastal contact or within
six hours on either side. Each unique `SID` contributes one `main` track.
Of 6,561 positions, 728 lack `USA_WIND`. The plot shows the 5,750 intervals
with wind estimates at both endpoints. All 114 event markers fall within
these portions of the tracks. The continuous `coolwarm` scale spans 10–165 kt
and varies linearly with wind speed.

Cartopy renders a Robinson projection centered on 180° using Natural Earth
[land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/)
and [coastlines](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-coastline/)
at 1:110 million. Event coordinates follow the
[GSHHG 2.3.7 catalog method](../../docs/methodology.md). The simplified
shoreline may omit small islands or appear offset from a landfall marker.

## Reproduction

Run from the project root with the frozen
[release](../../data/manifests/coastal_catalog_2022_2024_v2026-09-22.json).
Cartopy caches both Natural Earth layers in `data/cache/cartopy/` on first use.

```bash
conda run --name ai-weather-eval python scripts/plot_coastal_events.py
```

The [script](../../scripts/plot_coastal_events.py) writes
`reports/figures/ab_typhoon_tracks.tif` (9360 × 4740 px, RGB, lossless LZW,
600 DPI). The figure uses Arial at 16 pt. The vertical color scale is on
the right. The [notebook](../../notebooks/plot_ab_tracks.ipynb)
checks the sample by year and basin and displays a preview of the same figure.

## Comparing colors

Use the following command to compare four palettes in the western North Pacific,
where many tracks intersect. The manuscript figure stays unchanged.

```bash
conda run --name ai-weather-eval python scripts/plot_coastal_events.py --compare
```

The comparison and three alternative global maps are written to
`outputs/coastal_events/palettes/` as 600 DPI TIFFs with PNG previews.
All maps use the same wind range, track widths and event locations.

| Panel | Track color | Landfall | Closest approach |
| --- | --- | --- | --- |
| A | Original `coolwarm` | Black circle | Open black diamond |
| B | Original `coolwarm` | Dark teal circle | Gold diamond with a dark rim |
| C | Light teal through blue and purple to deep red | Black circle | Gold diamond with a dark rim |
| D | Light to dark blue | Vermilion circle | Open purple diamond |

For B or C, use “Gold diamonds” in place of “Open diamonds” in the caption.
