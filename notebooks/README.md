# Notebooks

[Coastal tropical cyclone tracks](plot_ab_tracks.ipynb) checks the frozen A+B
sample by UTC reference year and basin, then regenerates and previews the
[global map](../reports/figures/ab_typhoon_tracks.tif) with a continuous
`coolwarm` wind scale (10–165 kt). The print figure uses 600 DPI and 16 pt
Arial or Liberation Sans.

Use the `ai-weather-eval` kernel or run the script from the repository root.

```bash
conda run --name ai-weather-eval python scripts/plot_coastal_events.py
```

Clear outputs and execution counts before committing. Keep reusable analysis
code in `src/ai_weather_eval/` and figure generation in `scripts/`.
