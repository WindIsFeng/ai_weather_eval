"""Map frozen A+B coastal events and IBTrACS main tracks with reported winds."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import cartopy
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from PIL import Image

from ai_weather_eval.catalog.ibtracs import load_ibtracs_csv

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2022_2024_v2026-09-22"
MANIFEST = ROOT / f"data/manifests/coastal_catalog_{VERSION}.json"
EVENTS = ROOT / f"data/catalogs/coastal_impact_events_{VERSION}.csv"
FIGURE = ROOT / "reports/figures/ab_typhoon_tracks.tif"
PREVIEW = ROOT / "outputs/coastal_events/ab_typhoon_tracks_preview.png"
TRIALS = PREVIEW.parent / "palettes"
GEOGRAPHIC = ccrs.PlateCarree()
PROJECTION = ccrs.Robinson(central_longitude=180)
DPI = 600
INK = "#111b25"
WIND_TICKS = [10, 34, 64, 83, 96, 113, 137, 165]
WIND_NORM = mpl.colors.Normalize(WIND_TICKS[0], WIND_TICKS[-1])


@dataclass(frozen=True)
class Palette:
    wind: mpl.colors.Colormap
    outline: str
    landfall: str
    approach_fill: str
    approach_edge: str


COOLWARM = mpl.colormaps["coolwarm"]
TEAL_CRIMSON = mpl.colors.LinearSegmentedColormap.from_list(
    "teal_crimson",
    list(
        zip(
            WIND_NORM(WIND_TICKS),
            [
                "#9ccdda",
                "#49aec1",
                "#327fc3",
                "#665bb2",
                "#8f4192",
                "#a42661",
                "#930c2c",
                "#54031c",
            ],
            strict=True,
        )
    ),
    N=1024,
)
BLUES = mpl.colors.LinearSegmentedColormap.from_list(
    "coastal_blues",
    ["#a2cde0", "#529fd2", "#1f7eac", "#10629d", "#11447c", "#102650"],
    N=1024,
)
ORIGINAL = Palette(COOLWARM, "#627589", INK, "white", INK)
ALTERNATIVES = {
    "b_coolwarm_gold": Palette(COOLWARM, "#627589", "#00463c", "#ffdc42", "#221733"),
    "c_teal_crimson": Palette(TEAL_CRIMSON, "white", "#12151a", "#ffd251", "#162432"),
    "d_blues": Palette(BLUES, "white", "#da3d0a", "white", "#58076c"),
}


def configure_style():
    cartopy.config["data_dir"] = ROOT / "data/cache/cartopy"
    for path in (ROOT / "data/cache/fonts").rglob("LiberationSans-*.ttf"):
        font_manager.fontManager.addfont(path)
    for family in ("Arial", "Liberation Sans"):
        try:
            font_manager.findfont(family, fallback_to_default=False)
            break
        except ValueError:
            continue
    else:
        raise RuntimeError("Install Arial or Liberation Sans before rendering.")
    mpl.rcParams.update(
        {
            "font.family": family,
            "font.size": 16,
            "text.color": INK,
            "axes.edgecolor": "#737980",
            "axes.linewidth": 0.8,
            "path.simplify": False,
        }
    )
    return family


def check_hash(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Input differs from the frozen release: {path}")


def load_sample(manifest):
    check_hash(EVENTS, manifest["artifacts"][EVENTS.relative_to(ROOT).as_posix()]["sha256"])
    source = ROOT / manifest["ibtracs"]["tracked_compressed_path"]
    check_hash(source, manifest["ibtracs"]["tracked_compressed_sha256"])
    events = pd.read_csv(EVENTS, keep_default_na=False, na_values=[""])
    if not (
        events.case_id.is_unique
        and events.qc_status.eq("passed").all()
        and events.tier.isin(["A", "B"]).all()
        and events.storm_id.nunique() == 83
        and events.reference_event.value_counts().to_dict()
        == {"landfall": 85, "coastal_approach": 29}
    ):
        raise ValueError("Unexpected coastal event population")

    data = load_ibtracs_csv(source)
    tracks = data[data.SID.isin(events.storm_id) & data.TRACK_TYPE_NORMALIZED.eq("main")].copy()
    # All selected tracks fit in one Pacific-centred window, including LON > 180.
    tracks["x"] = tracks.LON % 360
    groups = tracks.groupby("SID")
    if (
        set(tracks.SID) != set(events.storm_id)
        or groups.x.diff().abs().max() > 180
        or groups.ISO_TIME.diff().max() > pd.Timedelta(hours=6)
        or not tracks.USA_WIND.dropna().between(WIND_NORM.vmin, WIND_NORM.vmax).all()
    ):
        raise ValueError("Incomplete track, discontinuity or unexpected wind range")
    return events, tracks


def track_lines(tracks):
    """Vary colour linearly along observed intervals. Never interpolate over missing winds."""
    segments, winds = [], []
    for _, storm in tracks.groupby("SID"):
        xy = PROJECTION.transform_points(GEOGRAPHIC, storm.x.to_numpy(), storm.LAT.to_numpy())[
            :, :2
        ]
        wind = storm.USA_WIND.to_numpy(float)
        valid = np.isfinite(wind[:-1]) & np.isfinite(wind[1:])
        if not valid.any():
            raise ValueError(f"No consecutive wind reports for {storm.SID.iloc[0]}")
        # Subdivide only for rendering, sampling the gradient at subsegment midpoints.
        points = np.linspace(xy[:-1][valid], xy[1:][valid], 9, axis=1)
        values = np.linspace(wind[:-1][valid], wind[1:][valid], 9, axis=1)
        segments.append(np.stack((points[:, :-1], points[:, 1:]), axis=2).reshape(-1, 2, 2))
        winds.append(((values[:, :-1] + values[:, 1:]) / 2).ravel())
    return np.concatenate(segments), np.concatenate(winds)


def draw_tracks(ax, tracks, palette):
    segments, wind = track_lines(tracks)
    # The coolwarm midpoint needs a dark edge on light backgrounds.
    ax.add_collection(
        LineCollection(
            segments,
            colors=palette.outline,
            linewidths=2.4,
            capstyle="round",
            zorder=3,
        ),
        autolim=False,
    )
    lines = LineCollection(
        segments, cmap=palette.wind, norm=WIND_NORM, linewidths=1.95, capstyle="round", zorder=4
    )
    lines.set_array(wind)
    ax.add_collection(lines, autolim=False)
    return lines


def draw_panel(ax, cax, events, tracks, palette, legend_center):
    ax.add_feature(cfeature.LAND.with_scale("110m"), facecolor="#e5e5e5", edgecolor="none")
    ax.coastlines(resolution="110m", color="#85898d", linewidth=0.45)
    lines = draw_tracks(ax, tracks, palette)
    markers = {
        "landfall": dict(marker="o", ms=6.6, mfc=palette.landfall, mec="white", mew=0.85),
        "coastal_approach": dict(
            marker="D", ms=5.2, mfc=palette.approach_fill, mec=palette.approach_edge, mew=1.35
        ),
    }
    keys = []
    for kind, label in [
        ("landfall", "Landfall"),
        ("coastal_approach", "Closest approach"),
    ]:
        group = events[events.reference_event == kind]
        # The reference location for a non-landfall event is the storm centre at sea.
        (handle,) = ax.plot(
            group.longitude,
            group.latitude,
            ls="none",
            transform=GEOGRAPHIC,
            label=label,
            zorder=5,
            **markers[kind],
        )
        keys.append(handle)
    ax.figure.legend(
        handles=keys,
        loc="center",
        bbox_to_anchor=legend_center,
        ncols=2,
        markerscale=1.45,
        frameon=False,
        handletextpad=0.45,
        handlelength=1.7,
        columnspacing=2.7,
    )
    cb = ax.figure.colorbar(lines, cax=cax, orientation="vertical", ticks=WIND_TICKS)
    cb.set_label("1-min maximum sustained wind (kt)", labelpad=8)
    cb.ax.tick_params(length=2.5, pad=3)
    cb.outline.set_visible(False)


def build_figure(events, tracks, palette=ORIGINAL):
    fig = plt.figure(figsize=(15.6, 7.9), facecolor="white")
    ax = fig.add_axes([0.01, 0.077, 0.903, 0.91], projection=PROJECTION, facecolor="white")
    ax.set_global()
    cax = fig.add_axes([0.927, 0.145, 0.014, 0.774])
    draw_panel(ax, cax, events, tracks, palette, (0.4615, 0.038))
    return fig


def comparison(events, tracks):
    """Use the same crowded western North Pacific window in each colour proof."""
    fig = plt.figure(figsize=(16.8, 9.2), facecolor="white")
    for i, palette in enumerate([ORIGINAL, *ALTERNATIVES.values()]):
        x, y = (i % 2) / 2, (1 - i // 2) / 2
        ax = fig.add_axes([x + 0.01, y + 0.066, 0.416, 0.414], projection=PROJECTION)
        ax.set_xlim(-7.65e6, -1.05e6)
        ax.set_ylim(0.65e6, 4.25e6)
        ax.text(0.025, 0.955, "ABCD"[i], weight="bold", transform=ax.transAxes, va="top")
        cax = fig.add_axes([x + 0.435, y + 0.077, 0.010, 0.392])
        draw_panel(ax, cax, events, tracks, palette, (x + 0.218, y + 0.032))
    return fig


def save(fig, path=FIGURE, preview=PREVIEW):
    path.parent.mkdir(parents=True, exist_ok=True)
    preview.parent.mkdir(parents=True, exist_ok=True)
    fig.set_dpi(DPI)
    fig.canvas.draw()
    with Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB") as rgb:
        rgb.save(path, dpi=(DPI, DPI), compression="tiff_lzw")
        preview_size = tuple(round(size * 100) for size in fig.get_size_inches())
        rgb.thumbnail(preview_size, Image.Resampling.LANCZOS)
        rgb.save(preview)
    with Image.open(path) as image:
        if image.info["dpi"] != (DPI, DPI) or image.mode != "RGB":
            raise ValueError(f"Unexpected TIFF properties: {path}")
        print(path.relative_to(ROOT), image.size, image.info["dpi"])
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Write colour proofs to outputs/ without changing the manuscript map",
    )
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    events, tracks = load_sample(manifest)
    print(configure_style(), tracks.SID.nunique(), "storms,", len(events), "events")
    if args.compare:
        save(comparison(events, tracks), TRIALS / "comparison.tif", TRIALS / "comparison.png")
        for stem, palette in ALTERNATIVES.items():
            save(
                build_figure(events, tracks, palette),
                TRIALS / f"{stem}.tif",
                TRIALS / f"{stem}.png",
            )
    else:
        save(build_figure(events, tracks))


if __name__ == "__main__":
    main()
