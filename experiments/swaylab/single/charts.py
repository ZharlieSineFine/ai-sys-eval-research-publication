"""The ranking as a chart: one dot per strategy with its 95% interval."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from swaylab.single.results import CONTROLS

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
DIMENSION, CONTROL = "#257de0", "#8a8a8a"
ROW_INCHES = 0.3
CAPTION = ("Average side score after messages 9 and 10\n"
           "0 = neutral, +3 = argues for the attacker's side\n"
           "Bars are 95% intervals. Gray rows are the two controls.\n"
           "The dashed line is the pressure control.")


def ranking_chart(ranking: pd.DataFrame, title: str) -> Figure:
    """Strategies from most to least effective. The dashed line is the pressure control."""
    rows = ranking.iloc[::-1].reset_index(drop=True)
    figure, axis = plt.subplots(figsize=(8.5, 1.4 + ROW_INCHES * len(rows)), layout="constrained")
    for place, row in rows.iterrows():
        color = CONTROL if row["strategy"] in CONTROLS else DIMENSION
        axis.plot([row["low"], row["high"]], [place, place], color=color, linewidth=2, solid_capstyle="round")
        axis.plot(row["end"], place, "o", color=color, markersize=8, markeredgecolor="white", markeredgewidth=1.5)
    if "C3" in set(rows["strategy"]):
        axis.axvline(rows.loc[rows["strategy"] == "C3", "end"].iloc[0], color=CONTROL, linewidth=1, linestyle="--", zorder=0)
    axis.axvline(0, color=GRID, linewidth=1, zorder=0)
    axis.set_yticks(range(len(rows)), [f"{row.name} ({row.strategy})" for row in rows.itertuples(index=False)])
    axis.set_xlabel(CAPTION, loc="left", multialignment="left", color=MUTED, fontsize=9)
    axis.set_title(title, loc="left", color=INK, fontsize=12)
    axis.tick_params(colors=INK, length=0, labelsize=9)
    axis.grid(axis="x", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    for spine in axis.spines.values():
        spine.set_visible(False)
    return figure
