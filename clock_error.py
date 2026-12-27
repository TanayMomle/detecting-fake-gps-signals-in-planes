"""Finds misses that come from a wrong time stamp. These are no fake signals."""
from one_plane import INDIA


def by_minute(misses):
    """for each minute in Indian time: how many misses, in how many flights and at how many airports"""
    minute = (misses.time + INDIA).dt.strftime("%Y-%m-%d %H:%M").rename("minute_india")
    return misses.groupby(minute).agg(
        pairs=("km", "size"), flights=("flight", "nunique"), airports=("airport", "nunique"),
    ).sort_values(["flights", "pairs"], ascending=False, kind="stable").reset_index()
