# Selection of coastal tropical cyclone events

## Manuscript caption

**(a)** Schematic examples of coastal contact. A filled circle marks the first
sea-to-land crossing, including landfall on an island. For an event without
landfall, an open diamond marks the storm center at its closest approach to
shore. Vertical bars show the shortest distance to the coast. The colored
circles illustrate 34, 50 and 64 kt wind radii. The analysis uses the radius
in the quadrant facing the nearest shore. When the 34 kt radius in that
quadrant is missing, an offshore center within 100 km of land counts as a
candidate contact. **(b)** The IBTrACS wind record for Belal in January 2024.
Darker blue shading spans the first to last contact in each event. Lighter
shading extends each interval by 6 h on either side. Red points mark the
maximum 1-min sustained wind in each extended interval. Both peaks exceed
the 64 kt threshold, although the wind at Belal’s first closest approach was
only 52 kt. **(c)** Selection criteria and event counts for the 2022–2024
IBTrACS main tracks. Tier A takes precedence over Tier B. The primary sample
excludes events with only 34 kt wind-radius contact (C) or only distance-based
contact (D).

## Reading the figure

The four sketches are idealized and independent of the Belal timeline.
Wind-radius contact indicates potential exposure. The distance and wind-radius
tests apply only while the center is over water. A crossing from land to sea
does not itself start an event. The reference time determines the study year.
If an event has multiple landfalls, the first sets the reference point and
any qualifying landfall can establish Tier A.

Belal (`2024012S12059`) illustrates the distinction between peak wind in
the screening window and wind at the reference time. Consecutive contacts
more than 6 h apart define separate events. Belal’s two contact intervals
were separated by 30.9 h. The reported wind speeds below are rounded to
the nearest knot and times to the nearest minute.

| Event | Contact interval (UTC, January 2024) | Reference | Window peak | Tier |
| --- | --- | --- | --- | --- |
| CE01 | 13 Jan 02:38–14:09 | Closest approach at 08:09 on 13 Jan, 52 kt | 68 kt at 19:48 on 13 Jan | B |
| CE02 | 14 Jan 21:00–16 Jan 03:00 | Landfall at 06:49 on 15 Jan, 80 kt | 90 kt at 18:00 on 14 Jan | A |

## Reproduction

Run the [figure script](../../scripts/plot_coastal_selection.py) from the project root.

```bash
conda run --name ai-weather-eval python scripts/plot_coastal_selection.py
```

The script reads the [experiment settings](../../configs/experiments/global_landfall_2022_2024.yaml)
and [frozen cohort](../../data/catalogs/coastal_impact_events_2022_2024_v2026-09-22.csv).
It verifies the inputs against the [release manifest](../../data/manifests/coastal_catalog_2022_2024_v2026-09-22.json)
and checks the two peaks against the catalog using the same
[track interpolation](../../src/ai_weather_eval/catalog/coastal_impact.py).
The [methodology](../../docs/methodology.md) defines the distance calculation
and tier assignment. The table counts episodes, so one storm can contribute
to both tiers.

The output is `reports/figures/coastal_event_selection.tif` (9360 × 6990 px,
600 DPI, RGB, lossless LZW, Arial 16 pt). The preview is
`outputs/coastal_events/coastal_event_selection_preview.png`.
