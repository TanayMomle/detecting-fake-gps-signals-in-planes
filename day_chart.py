"""Draws for each day the planes near Delhi that the method caught and the planes with a wrong GPS height."""
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from chart import GREY, GRID, TEXT

# the same first two colours as in chart.py, colour-blind readers can tell them apart
OPINIONS = {"caught": ("caught by the three checks", "#257de0"), "wrong_height": ("wrong GPS height", "#f47230")}
BAR = 0.38


def draw_days(counts, delhi_days):
    """counts has one row for each day with the two numbers"""
    fig = Figure(figsize=(10, 4.7), dpi=150, layout="constrained", facecolor="white")
    axis = fig.subplots()
    at = np.arange(len(counts))
    marked = at[counts.day.isin(delhi_days)]
    axis.axvspan(marked[0] - 0.5, marked[-1] + 0.5, color="#f3f3f3", linewidth=0, zorder=0)
    axis.text(marked[0] - 0.42, 0.97, "days with fake GPS near Delhi", transform=axis.get_xaxis_transform(), va="top", color=GREY, fontsize=9)
    for side, (column, (name, colour)) in zip((-0.5, 0.5), OPINIONS.items()):
        bars = axis.bar(at + side * (BAR + 0.03), counts[column], BAR, label=name, color=colour, zorder=3)
        axis.bar_label(bars, padding=2, color=TEXT, fontsize=9)
    axis.set_xticks(at, pd.to_datetime(counts.day).dt.strftime("%d %b").str.lstrip("0"))
    axis.set_ylabel("planes near Delhi", color=GREY)
    axis.grid(axis="y", color=GRID, linewidth=1)
    axis.tick_params(colors=GREY, length=0, pad=6)
    for side in axis.spines.values():
        side.set_visible(False)
    fig.legend(*axis.get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False, labelcolor=TEXT)
    fig.supxlabel("One plane counts once a day. A day is one UTC day of 2025. The three checks never use the GPS height.", color=GREY, fontsize=9)
    return fig
