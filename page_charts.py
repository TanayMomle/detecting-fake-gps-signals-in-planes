"""Draws the charts of the web page below the map. Each one takes its numbers from one table in results/."""
import pandas as pd

from page_look import FIRST, SECOND, plain_chart

MARGIN = dict(l=48, r=8, t=56, b=48)


def short_days(days):
    """the day over the month, so that 13 days fit next to each other on a phone"""
    return [f"{day.day}<br>{day:%b}" for day in pd.to_datetime(days)]


def bars_by_day(days, first, second):
    """two bars for each day. first and second are the name and the numbers"""
    chart = plain_chart()
    for (name, planes), colour in ((first, FIRST), (second, SECOND)):
        chart.add_bar(x=short_days(days), y=planes.tolist(), name=name, marker_color=colour, hovertemplate="%{y} planes<extra></extra>")
    chart.update_xaxes(ticks="")
    chart.update_yaxes(title_text="planes")
    return chart.update_layout(margin=MARGIN, bargap=0.25, bargroupgap=0.08)


def jumps_by_day(days):
    others = days[["Mumbai", "Bengaluru", "Hyderabad", "Kolkata", "Chennai"]].max(axis=1)
    return bars_by_day(days.day, ("Delhi", days.Delhi), ("highest of the other five airports", others))
