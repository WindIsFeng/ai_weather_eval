"""Map the frozen A+B coastal events and full IBTrACS main tracks on one figure."""

from __future__ import annotations

import hashlib
import json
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
from matplotlib.lines import Line2D
from PIL import Image

from ai_weather_eval.catalog.ibtracs import load_ibtracs_csv

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2022_2024_v2026-09-22"
MANIFEST = ROOT / f"data/manifests/coastal_catalog_{VERSION}.json"
EVENTS = ROOT / f"data/catalogs/coastal_impact_events_{VERSION}.csv"
FIGURE = ROOT / "reports/figures/ab_typhoon_tracks.tif"
PREVIEW = ROOT / "outputs/coastal_events/ab_typhoon_tracks_preview.png"
GEOGRAPHIC = ccrs.PlateCarree()
PROJECTION = ccrs.Robinson(central_longitude=180)
DPI = 600
INK = "#111b25"
MISSING = "#818e97"
WIND_TICKS = [10, 34, 64, 83, 96, 113, 137, 165]
WIND_NORM = mpl.colors.Normalize(WIND_TICKS[0], WIND_TICKS[-1])
WIND_CMAP = mpl.colormaps["coolwarm"]
MARKERS = {
    "landfall": dict(marker="o", ms=6.6, mfc=INK, mec="white", mew=0.85),
    "coastal_approach": dict(marker="D", ms=5.2, mfc="white", mec=INK, mew=1.35),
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
    segments, winds, missing = [], [], []
    for _, storm in tracks.groupby("SID"):
        xy = PROJECTION.transform_points(GEOGRAPHIC, storm.x.to_numpy(), storm.LAT.to_numpy())[
            :, :2
        ]
        wind = storm.USA_WIND.to_numpy(float)
        valid = np.isfinite(wind[:-1]) & np.isfinite(wind[1:])
        # Preserve dash continuity across successive fixes without wind reports.
        changes = np.diff(np.r_[False, ~valid, False].astype(int))
        for start, end in zip(np.where(changes == 1)[0], np.where(changes == -1)[0], strict=True):
            missing.append(xy[start : end + 1])
        # Subdivide only for rendering, sampling the gradient at subsegment midpoints.
        points = np.linspace(xy[:-1][valid], xy[1:][valid], 9, axis=1)
        values = np.linspace(wind[:-1][valid], wind[1:][valid], 9, axis=1)
        segments.append(np.stack((points[:, :-1], points[:, 1:]), axis=2).reshape(-1, 2, 2))
        winds.append(((values[:, :-1] + values[:, 1:]) / 2).ravel())
    return np.concatenate(segments), np.concatenate(winds), missing


def draw_tracks(ax, tracks):
    segments, wind, missing = track_lines(tracks)
    ax.add_collection(
        LineCollection(
            missing,
            colors=MISSING,
            linewidths=1.45,
            linestyles=(0, (3, 1.8)),
            zorder=2,
        ),
        autolim=False,
    )
    # A thin outline keeps coolwarm's pale midpoint legible against land and ocean.
    ax.add_collection(
        LineCollection(
            segments,
            colors="#627589",
            linewidths=2.4,
            capstyle="round",
            zorder=3,
        ),
        autolim=False,
    )
    lines = LineCollection(
        segments, cmap=WIND_CMAP, norm=WIND_NORM, linewidths=1.95, capstyle="round", zorder=4
    )
    lines.set_array(wind)
    ax.add_collection(lines, autolim=False)
    return lines


def build_figure(events, tracks):
    fig = plt.figure(figsize=(14.4, 8.4), facecolor="white")
    ax = fig.add_axes([0.01, 0.133, 0.98, 0.855], projection=PROJECTION, facecolor="white")
    ax.set_global()
    ax.add_feature(cfeature.LAND.with_scale("110m"), facecolor="#e5e5e5", edgecolor="none")
    ax.coastlines(resolution="110m", color="#85898d", linewidth=0.45)
    lines = draw_tracks(ax, tracks)
    keys = []
    for kind, label in [
        ("landfall", "First landfall"),
        ("coastal_approach", "Closest approach without landfall"),
    ]:
        group = events[events.reference_event == kind]
        # The reference location for a non-landfall event is the storm centre at sea.
        (handle,) = ax.plot(
            group.longitude,
            group.latitude,
            ls="none",
            transform=GEOGRAPHIC,
            label=f"{label} ({len(group)})",
            zorder=5,
            **MARKERS[kind],
        )
        keys.append(handle)
    keys.append(Line2D([], [], color=MISSING, lw=2, ls=(0, (3, 1.8)), label="Wind unavailable"))
    fig.legend(
        handles=keys,
        loc="center",
        bbox_to_anchor=(0.5, 0.027),
        ncols=3,
        markerscale=1.45,
        frameon=False,
        handletextpad=0.45,
        handlelength=1.7,
        columnspacing=2.7,
    )
    fig.text(0.065, 0.103, "1-min maximum sustained wind (kt)", va="center")
    cax = fig.add_axes([0.33, 0.091, 0.595, 0.024])
    cb = fig.colorbar(lines, cax=cax, orientation="horizontal", ticks=WIND_TICKS)
    cb.ax.tick_params(length=2.5, pad=3)
    cb.outline.set_visible(False)
    return fig


def save(fig):
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    fig.set_dpi(DPI)
    fig.canvas.draw()
    with Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB") as rgb:
        rgb.save(FIGURE, dpi=(DPI, DPI), compression="tiff_lzw")
        rgb.thumbnail((1440, 840), Image.Resampling.LANCZOS)
        rgb.save(PREVIEW)
    with Image.open(FIGURE) as image:
        if image.info["dpi"] != (DPI, DPI) or image.mode != "RGB":
            raise ValueError(f"Unexpected TIFF properties: {FIGURE}")
        print(FIGURE.relative_to(ROOT), image.size, image.info["dpi"])


def main():
    manifest = json.loads(MANIFEST.read_text())
    events, tracks = load_sample(manifest)
    print(configure_style(), tracks.SID.nunique(), "storms,", len(events), "events")
    fig = build_figure(events, tracks)
    save(fig)
    plt.close(fig)


if __name__ == "__main__":
    main()
