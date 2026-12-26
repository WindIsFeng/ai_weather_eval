"""Illustrate the coastal episode rules with schematics and Belal's frozen best track."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from shapely.geometry import LineString, Polygon

from ai_weather_eval.catalog.coastal_impact import _densify_track
from ai_weather_eval.config import load_yaml

if __package__:
    from . import plot_coastal_events as maps
else:
    import plot_coastal_events as maps

ROOT = maps.ROOT
FIGURE = ROOT / "reports/figures/coastal_event_selection.tif"
PREVIEW = ROOT / "outputs/coastal_events/coastal_event_selection_preview.png"
CONFIG = ROOT / "configs/experiments/global_landfall_2022_2024.yaml"
BELAL = "2024012S12059"
W, H = 15.6, 11.65  # inches
INK = maps.INK
BLUE = "#175582"
COOL = "#d6e8f5"
LIGHT = "#eff5fa"
MUTED = "#455965"
RULE = "#aabdc8"
RED = "#ad3943"
RADII = {
    34: (0.95, "#cfe5fa", "#477fb9"),
    50: (0.62, "#ffdfa5", "#c57a1c"),
    64: (0.34, "#f8a498", "#b43840"),
}


def label(fig, x, y, s, *, bold=False, color=INK, ha="left"):
    """Position type in inches measured from the upper left."""
    fig.text(
        x / W, 1 - y / H, s, ha=ha, va="center", color=color, weight="bold" if bold else "normal"
    )


def panel(fig, x, y, width, height):
    return fig.add_axes([x / W, 1 - (y + height) / H, width / W, height / H])


def key_marker(ax, x, y, event):
    style = maps.MARKERS[event].copy()
    style.update(ms=12 if event == "landfall" else 9.5, mew=1.7)
    ax.plot(x, y, ls="none", **style, zorder=9)


def landfall(ax):
    """An island and a mainland crossing illustrate which point is retained."""
    angle = np.linspace(0, 2 * np.pi, 180)
    r = 1 + 0.08 * np.cos(3 * angle) + 0.04 * np.sin(7 * angle) + 0.025 * np.sin(13 * angle)
    island = Polygon(np.c_[-0.23 + 0.57 * r * np.cos(angle), 0.93 + 0.40 * r * np.sin(angle)])
    ax.fill(*island.exterior.xy, color="#e5e5e5", lw=0)
    x = np.linspace(-1.65, 1.27, 200)
    y = 0.35 + 0.23 * (x + 1.65) + 0.127 * (x + 1.65) ** 2
    segment = LineString(np.c_[x, y]).intersection(island)
    key_marker(ax, *segment.coords[0], "landfall")
    ax.text(-1.23, 1.20, "Sea", color=MUTED, ha="center", va="center", style="italic")
    ax.text(-1.23, 1.96, "Land", color=MUTED, ha="center", va="center", style="italic")
    return x, y


def contacts(fig, rule):
    label(fig, 0.22, 0.25, "(a)   Coastal contact", bold=True)
    fig.add_artist(
        FancyArrowPatch(
            (4.4 / W, 1 - 0.25 / H),
            (4.96 / W, 1 - 0.25 / H),
            arrowstyle="-|>",
            mutation_scale=17,
            color=INK,
            lw=2,
            transform=fig.transFigure,
        )
    )
    label(fig, 5.06, 0.25, "Storm track", color=MUTED)
    label(fig, 8.12, 0.25, "Wind radii", color=MUTED)
    for i, (speed, (_, fill, edge)) in enumerate(RADII.items()):
        x = 9.74 + 1.97 * i
        fig.add_artist(
            Rectangle(
                (x / W, 1 - 0.335 / H),
                0.30 / W,
                0.17 / H,
                transform=fig.transFigure,
                fc=fill,
                ec=edge,
                lw=1.2,
            )
        )
        label(fig, x + 0.42, 0.25, f"{speed} kt")

    # Idealized coastlines. The nearest shore lies directly north of the offshore
    # centre at x=0, so the central offsets can be compared with the three radii.
    titles = ["Landfall", "Closest approach", "34 kt contact only", "Distance only"]
    captions = [
        "First sea-to-land crossing",
        "50 kt radius reaches shore",
        "Excluded (Tier C)",
        "Excluded (Tier D)",
    ]
    x = np.linspace(-1.83, 1.83, 501)
    for i, (title, caption) in enumerate(zip(titles, captions, strict=True)):
        left = 0.21 + 3.84 * i
        ax = panel(fig, left, 0.56, 3.66, 2.67)
        ax.set(xlim=(-1.83, 1.83), ylim=(0, 2.67), aspect="equal")
        ax.set_axis_off()
        offset = [1.52, 1.51, 1.81, 1.75][i]
        relief = (
            0.15 + 0.08 * np.cos(5 * x + i) + 0.05 * np.sin(12 * x) + 0.025 * np.cos(24 * x + i)
        )
        shore = offset + (1 - np.exp(-4 * x * x)) * relief
        ax.fill_between(x, shore, 2.67, color="#e5e5e5", lw=0)
        ax.text(0, 2.37, title, va="center", ha="center", weight="bold")
        if i == 0:
            xx, yy = landfall(ax)
        else:
            xx = np.linspace(-1.65, 1.65, 200)
            cy = 1.03 if i < 3 else 0.74
            yy = cy - 0.22 * xx**2
            if i < 3:
                for radius, fill, edge in RADII.values():
                    ax.add_patch(Circle((0, cy), radius, fc=fill, ec="none", zorder=0))
                    ax.add_patch(Circle((0, cy), radius, fc="none", ec=edge, lw=1.5, zorder=2))
            ax.annotate(
                "",
                (0, offset),
                (0, cy),
                arrowprops={
                    "arrowstyle": "|-|",
                    "lw": 1.05,
                    "color": INK,
                    "shrinkA": 0,
                    "shrinkB": 0,
                    "mutation_scale": 10,
                },
                zorder=7,
            )
            if i == 3:
                distance = rule["missing_radius_distance_km"]
                ax.text(0.11, (cy + offset) / 2, f"≤ {distance} km", va="center")
                ax.text(0, 0.24, "34 kt radius missing", ha="center", va="center", color=MUTED)
            key_marker(ax, 0, cy, "coastal_approach")
        ax.plot(xx[:-4], yy[:-4], color=INK, lw=2.1, zorder=6)
        ax.annotate(
            "",
            (xx[-1], yy[-1]),
            (xx[-12], yy[-12]),
            arrowprops={
                "arrowstyle": "-|>",
                "color": INK,
                "lw": 2.1,
                "shrinkA": 0,
                "shrinkB": 0,
                "mutation_scale": 17,
            },
            zorder=6,
        )
        label(fig, left + 1.83, 3.43, caption, color=MUTED if i >= 2 else INK, ha="center")


def timeline(fig, events, tracks, rule):
    """Plot the actual IBTrACS wind series and catalog times, including both padded windows."""
    subset = events[events.storm_id == BELAL].sort_values("episode_index")
    first, second = subset.itertuples(index=False)
    origin = pd.Timestamp("2024-01-12 15:00", tz="UTC")

    def hours(when):
        return (pd.Timestamp(when) - origin) / pd.Timedelta(hours=1)

    wind = tracks[tracks.SID == BELAL]
    t = (wind.ISO_TIME - origin) / pd.Timedelta(hours=1)
    threshold = rule["coastal_peak_threshold_kt"]
    pad = rule["intensity_window_hours"]
    split = rule["episode_gap_hours"]
    label(fig, 0.22, 4.03, "(b)   Episode timing and intensity", bold=True)
    label(fig, 15.38, 4.03, "Belal, January 2024 (UTC)", ha="right", color=MUTED)
    label(
        fig,
        0.22,
        4.42,
        f"A gap > {split} h between contacts starts a new event.  "
        f"Peak 1-min wind must reach {threshold} kt during contact "
        f"or within {pad} h on either side.",
    )

    ax = panel(fig, 1.12, 5.55, 14.21, 2.46)
    ax.set(xlim=(0, 96), ylim=(25, 104))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylabel("Wind speed (kt)", labelpad=9)
    ax.set_xticks([9, 33, 57, 81], ["13 Jan", "14 Jan", "15 Jan", "16 Jan"])
    ax.set_yticks([40, threshold, 80, 100])
    ax.tick_params(pad=5, length=4)
    ax.get_yticklabels()[1].set_color(RED)
    ax.get_yticklabels()[1].set_weight("bold")
    ax.axhline(threshold, color=RED, lw=1.45, ls=(0, (5, 3)), zorder=2)
    ax.plot(t, wind.USA_WIND, color=BLUE, lw=2.6, zorder=4)
    ax.plot(t, wind.USA_WIND, "o", ms=5, color=BLUE, zorder=4)
    xaxis = ax.get_xaxis_transform()
    dense = _densify_track(
        wind,
        maximum_spacing_km=rule["maximum_track_sample_spacing_km"],
        maximum_time_step_hours=rule["maximum_time_step_hours"],
        maximum_track_gap_hours=rule["maximum_track_gap_hours"],
    )
    times = (dense.ISO_TIME - origin) / pd.Timedelta(hours=1)
    for row in (first, second):
        a, b, ref = map(hours, (row.episode_start, row.episode_end, row.reference_time))
        for left, right, text, shade in [
            (a - pad, a, f"{pad} h", LIGHT),
            (a, b, "Contact", COOL),
            (b, b + pad, f"{pad} h", LIGHT),
        ]:
            ax.axvspan(
                left,
                right,
                ymax=1.16,
                facecolor=shade,
                edgecolor="white",
                lw=1,
                clip_on=False,
                zorder=0,
            )
            ax.text(
                (left + right) / 2,
                1.081,
                text,
                transform=xaxis,
                ha="center",
                va="center",
                color=BLUE,
                weight="bold" if text == "Contact" else "normal",
            )
        ax.text(
            (a + b) / 2, 34, f"Tier {row.tier}", weight="bold", color=BLUE, ha="center", va="center"
        )
        key_marker(ax, ref, row.reference_vmax_kt, row.reference_event)
        ax.annotate(
            f"{row.reference_vmax_kt:.0f} kt",
            (ref, row.reference_vmax_kt),
            xytext=(7, -12 if row.reference_event == "landfall" else -8),
            textcoords="offset points",
            va="top",
        )
        # Use the exact same dense samples and inclusive window as the catalog.
        window = dense.USA_WIND[times.between(a - pad, b + pad)]
        maximum, peak = window.max(), times[window.idxmax()]
        if not np.isclose(maximum, row.coastal_episode_vmax_kt):
            raise ValueError(f"Window peak differs from the frozen catalog for {row.case_id}")
        ax.plot(peak, maximum, "o", ms=8, mec="white", mew=1.1, color=RED, zorder=6)
        ax.annotate(
            f"{maximum:g} kt",
            (peak, maximum),
            xytext=(-9, 10),
            textcoords="offset points",
            ha="right",
            va="bottom",
            weight="bold",
            color=RED,
        )
    gap_start, gap_end = hours(first.episode_end), hours(second.episode_start)
    for edge in (gap_start, gap_end):
        ax.plot([edge, edge], [1.16, 1.33], transform=xaxis, clip_on=False, lw=0.9, color=RULE)
    ax.annotate(
        "",
        (gap_end, 1.30),
        (gap_start, 1.30),
        xycoords=xaxis,
        arrowprops={"arrowstyle": "<->", "color": MUTED, "lw": 1.25, "shrinkA": 0, "shrinkB": 0},
        annotation_clip=False,
    )
    ax.text(
        (gap_start + gap_end) / 2,
        1.30,
        f"{gap_end - gap_start:.1f} h gap",
        ha="center",
        va="center",
        transform=xaxis,
        color=MUTED,
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 3},
    )


def tiers(fig, events):
    label(
        fig,
        0.22,
        8.72,
        f"(c)   Primary sample of {len(events)} events from {events.storm_id.nunique()} storms",
        bold=True,
    )
    label(fig, 15.38, 8.72, "IBTrACS main tracks, 2022–2024", ha="right", color=MUTED)
    tab = panel(fig, 0.22, 9.03, 15.16, 2.41)
    tab.set(xlim=(0, 15.16), ylim=(0, 4))
    tab.set_axis_off()
    tab.axhspan(0, 1, fc=LIGHT, ec="none")
    for y in (0, 1, 3, 4):
        tab.axhline(y, color=RULE if y in (1, 3) else BLUE, lw=1.0, clip_on=False)
    counts = pd.crosstab(events.tier, events.reference_event)
    table = [
        ("Tier", "Criterion", "Landfall", "Closest approach", "Total"),
        (
            "A",
            "64 kt radius reaches shore or wind at any landfall ≥ 64 kt",
            *counts.loc["A", ["landfall", "coastal_approach"]],
            counts.loc["A"].sum(),
        ),
        (
            "B",
            "Otherwise, 50 kt radius reaches shore or landfall occurs",
            *counts.loc["B", ["landfall", "coastal_approach"]],
            counts.loc["B"].sum(),
        ),
        (
            "A + B",
            "All selected events",
            counts.landfall.sum(),
            counts.coastal_approach.sum(),
            len(events),
        ),
    ]
    for i, row in enumerate(table):
        for j, (x, text) in enumerate(zip([0.49, 1.19, 10.55, 12.75, 14.64], row, strict=True)):
            tab.text(
                x,
                3.5 - i,
                str(text),
                ha="left" if j == 1 else "center",
                va="center",
                weight="bold" if i in (0, 3) or j == 0 else "normal",
                color=BLUE if i == 3 else INK,
            )


def main():
    manifest = json.loads(maps.MANIFEST.read_text())
    events, tracks = maps.load_sample(manifest)
    maps.check_hash(CONFIG, manifest["configuration_sha256"][CONFIG.relative_to(ROOT).as_posix()])
    rule = load_yaml(CONFIG, expand_environment=False)["case_selection"]
    print(maps.configure_style())
    fig = maps.plt.figure(figsize=(W, H), facecolor="white")
    contacts(fig, rule)
    timeline(fig, events, tracks, rule)
    tiers(fig, events)
    maps.save(fig, FIGURE, PREVIEW)
    maps.plt.close(fig)


if __name__ == "__main__":
    main()
