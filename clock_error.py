"""Finds misses that come from a wrong time stamp. These are no fake signals."""
import pandas as pd

from distance import AIRPORTS, nearest_airport
from one_plane import INDIA


def by_minute(misses):
    """for each minute in Indian time: how many misses, in how many flights and at how many airports"""
    minute = (misses.time + INDIA).dt.strftime("%Y-%m-%d %H:%M").rename("minute_india")
    return misses.groupby(minute).agg(
        pairs=("km", "size"), flights=("flight", "nunique"), airports=("airport", "nunique"),
    ).sort_values(["flights", "pairs"], ascending=False, kind="stable").reset_index()


def reports_by_second(reports, start, end):
    """how many reports came in near each airport in every second from start to end, both in Indian time"""
    second = (reports.time + INDIA).dt.floor("s").rename("second_india")
    every_second = pd.date_range(start, end, freq="s", name="second_india")
    part = reports[second.isin(every_second)]
    counts = part.groupby([second, nearest_airport(part.lat, part.lon)[0]]).size().unstack(fill_value=0)
    return counts.reindex(index=every_second, columns=list(AIRPORTS), fill_value=0).reset_index()
