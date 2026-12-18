"""Phase anchoring on Landsat plot series with mixed seasonal regimes.

Runs ``PhenoLSP`` with ``hemisphere`` set to ``"north"``, ``"south"`` and ``"auto"``
on the centre-pixel Landsat series of the Parcelas-CL vegetation plots
(30-55 degrees S, Chile) and counts, per seasonal regime, how many plots get a
season longer than 300 days. A season that long means SOS and EOS were pinned
to the edges of the day-of-year window, i.e. the season wrapped the 1 January cut.

Input (not shipped with this repository)::

    <Biodiversity_Chile>/data/derived/obs_center_unified.parquet

Set ``BIODIV_CHILE`` to the root of that repository, or pass it as the first
argument. Outputs go to ``paper/results/`` and ``paper/figures/``.

    python paper/analysis/01_phase_anchoring_plots.py [path/to/Biodiversity_Chile]
"""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import xarray as xr

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PAPER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PAPER.parent))

import phenosensing as ps  # noqa: E402

MODES = ("north", "south", "auto")
LOS_LIMIT = 300  # days; longer than this is treated as an edge-pinned season
MIN_OBS = 20
# Regimes by the day of year of the first-harmonic peak.
REGIME_BINS = [0, 75, 135, 225, 320, 366]
REGIME_LABELS = ["summer (Jan-Mar)", "autumn", "winter", "spring", "summer (Dec)"]


def load_plots(root: Path) -> pd.DataFrame:
    obs = pd.read_parquet(root / "data" / "derived" / "obs_center_unified.parquet")
    obs = obs[obs["source"] == "parcelas_cl"].copy()
    ndvi = (obs["nir"] - obs["red"]) / (obs["nir"] + obs["red"])
    obs["kndvi"] = np.tanh(ndvi**2)
    return obs[np.isfinite(obs["kndvi"])]


def one_plot(group: pd.DataFrame) -> dict:
    group = group.sort_values("time")
    time = pd.DatetimeIndex(group["time"].values)
    da = xr.DataArray(
        group["kndvi"].to_numpy(dtype=float)[:, None, None],
        dims=("time", "y", "x"),
        coords={"time": time, "y": [0], "x": [0]},
    ).assign_coords(doy=("time", time.dayofyear.values), year=("time", time.year.values))

    phase = ps.season_phase(da).compute()
    shape = da.pheno.PhenoShape(interpolType="linear", rollWindow=5, nGS=46)
    row = {
        "lat": float(group["lat"].iloc[0]),
        "land_cover": group["mb_level2"].iloc[0],
        "n_obs": len(group),
        "peak_doy": float(phase["peak_doy"].values.squeeze()),
        "strength": float(phase["strength"].values.squeeze()),
        "aseasonal": bool(phase["aseasonal"].values.squeeze() > 0.5),
    }
    for mode in MODES:
        lsp = shape.pheno.PhenoLSP(hemisphere=mode, extraction="trs").compute()
        for metric in ("sos", "eos", "los"):
            row[f"{metric}_{mode}"] = float(lsp[metric].values.squeeze())
    return row


def main() -> None:
    warnings.filterwarnings("ignore")
    root = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BIODIV_CHILE", ""))
    if not (root / "data" / "derived" / "obs_center_unified.parquet").exists():
        raise SystemExit("Biodiversity_Chile not found: pass its path or set BIODIV_CHILE")

    rows = []
    for plot_id, group in load_plots(root).groupby("PlotObservationID"):
        if len(group) >= MIN_OBS:
            rows.append({"plot_id": plot_id, **one_plot(group)})
    plots = pd.DataFrame(rows)

    results = PAPER / "results"
    figures = PAPER / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    plots.to_csv(results / "phase_anchoring_plots.csv", index=False)

    seasonal = plots[~plots["aseasonal"]].copy()
    seasonal["regime"] = pd.cut(seasonal["peak_doy"], REGIME_BINS, labels=REGIME_LABELS)
    summary = seasonal.groupby("regime", observed=True).agg(n=("plot_id", "size"))
    for mode in MODES:
        summary[mode] = (
            (seasonal[f"los_{mode}"] > LOS_LIMIT).groupby(seasonal["regime"], observed=True).mean()
        )
    total = pd.DataFrame(
        {"n": [len(seasonal)]} | {m: [(seasonal[f"los_{m}"] > LOS_LIMIT).mean()] for m in MODES},
        index=["all seasonal plots"],
    )
    summary = pd.concat([summary, total])
    summary.index.name = "regime"
    summary.to_csv(results / "phase_anchoring_summary.csv", float_format="%.3f")

    print(f"plots: {len(plots)}  seasonal: {len(seasonal)}  aseasonal: {plots['aseasonal'].sum()}")
    print(summary.round(3).to_string())

    fig, ax = plt.subplots(figsize=(6.5, 3.2), constrained_layout=True)
    x = np.arange(len(summary))
    for i, mode in enumerate(MODES):
        ax.bar(x + (i - 1) * 0.27, summary[mode] * 100, width=0.27, label=f'"{mode}"')
    ax.set_xticks(x)
    ax.set_xticklabels([f"{r}\n(n = {n})" for r, n in zip(summary.index, summary["n"])], fontsize=8)
    ax.set_ylabel(f"plots with LOS > {LOS_LIMIT} d (%)")
    ax.legend(title="hemisphere", frameon=False, fontsize=8, title_fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(figures / "phase_anchoring_plots.pdf")
    fig.savefig(figures / "phase_anchoring_plots.png", dpi=200)


if __name__ == "__main__":
    main()
