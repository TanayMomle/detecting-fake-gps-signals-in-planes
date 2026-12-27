"""Draws the charts of the web page below the map. Each one takes its numbers from one table in results/."""
import pandas as pd

from page_look import FIRST, SECOND, plain_chart

MARGIN = dict(l=48, r=8, t=56, b=48)


def short_days(days):
    """the days as numbers, with the month below the first day of each month. More doesn't fit next to each other on a phone"""
    days = pd.to_datetime(days)
    return [f"{day.day}<br>{day:%b}" if first else str(day.day) for day, first in zip(days, days.dt.month.diff() != 0)]


def bars_by_day(days, first, second):
    """two bars for each day. first and second are the name and the numbers"""
    chart = plain_chart()
    for (name, planes), colour in ((first, FIRST), (second, SECOND)):
        chart.add_bar(x=short_days(days), y=planes.tolist(), name=name, marker_color=colour, hovertemplate="%{y} planes<extra></extra>")
    # without a fixed angle Plotly turns the days sideways on a phone, and then they cover each other
    chart.update_xaxes(type="category", ticks="", tickangle=0, dtick=1, tickfont_size=11)
    chart.update_yaxes(title_text="planes")
    return chart.update_layout(margin=MARGIN, bargap=0.25, bargroupgap=0.08)


def jumps_by_day(days):
    others = days[["Mumbai", "Bengaluru", "Hyderabad", "Kolkata", "Chennai"]].max(axis=1)
    return bars_by_day(days.day, ("Delhi", days.Delhi), ("highest of the other five airports", others))


def fake_sizes(fakes):
    """how many of 100 made fakes the three checks catch, for each size"""
    chart = plain_chart()
    for kind, name, colour, dash in (("jump", "sudden jumps", FIRST, "solid"), ("drift", "slow drifts", SECOND, "dash")):
        rows = fakes[fakes.kind == kind]
        chart.add_scatter(x=rows.size_km.tolist(), y=rows.together.tolist(), name=name, mode="lines+markers", line=dict(color=colour, width=2, dash=dash),
                          marker_size=8, hovertemplate="%{x} km: %{y} of 100<extra></extra>")
    # the sizes double about every step, so equal steps on the axis are equal factors. Not every size gets a number, a phone has no room
    chart.update_xaxes(type="log", tickvals=[0.5, 1, 2, 5, 12, 20, 40, 80], title_text="size of the fake in km")
    chart.update_yaxes(range=[0, 104], title_text="caught of 100")
    return chart.update_layout(margin=MARGIN)


def second_opinion(opinions):
    """near Delhi, the planes caught by the checks next to the planes with a wrong GPS height"""
    delhi = opinions[opinions.airport == "Delhi"]
    return bars_by_day(delhi.day, ("caught by the three checks", delhi.caught), ("wrong GPS height", delhi.wrong_height))


def late_batch(seconds):
    """the reports in each second near Hyderabad, and near the other five airports together"""
    chart = plain_chart()
    clock = seconds.second_india.str[-8:]
    others = seconds[["Delhi", "Mumbai", "Bengaluru", "Kolkata", "Chennai"]].sum(axis=1)
    chart.add_bar(x=clock.tolist(), y=seconds.Hyderabad.tolist(), name="near Hyderabad", marker_color=FIRST, hovertemplate="%{x}: %{y} reports<extra></extra>")
    chart.add_scatter(x=clock.tolist(), y=others.tolist(), name="near the other five airports together", mode="lines", line=dict(color=SECOND, width=2),
                      hovertemplate="%{x}: %{y} reports<extra></extra>")
    chart.update_xaxes(tickvals=[time for time in clock if time.endswith("0")], title_text="Indian time")
    chart.update_yaxes(title_text="reports in a second", rangemode="tozero")
    return chart.update_layout(margin=MARGIN, bargap=0.2)
