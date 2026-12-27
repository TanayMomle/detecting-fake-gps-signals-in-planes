"""Finds slow drifts. A normal plane misses a little in all directions, but in a drift all misses point the same way."""
import numpy as np

from miss_check import miss_parts

WINDOW = np.timedelta64(2, "m")
# after a longer silence a normal plane can have a big miss, see results/miss_by_gap.csv
LONGEST_GAP_SECONDS = 60
# found on 28 October 2025, see final_limit.py
LIMIT_KM = 5.63


def drift_km(flights):
    """for each report the length of the sum of all misses in the last 2 minutes

    It is empty when a gap inside these 2 minutes is longer than 60 seconds.
    """
    parts = miss_parts(flights)
    steps = np.column_stack([parts.east_km.fillna(0), parts.north_km.fillna(0), parts.seconds > LONGEST_GAP_SECONDS])
    times = flights.time.to_numpy()
    km = np.empty(len(flights))
    for rows in flights.groupby("flight").indices.values():
        # the first report inside the 2 minutes. Its own miss began before them, so it doesn't count
        first = np.searchsorted(times[rows], times[rows] - WINDOW)
        total = steps[rows].cumsum(axis=0)
        east, north, long_gaps = (total - total[first]).T
        km[rows] = np.where(long_gaps == 0, np.hypot(east, north), np.nan)
    return km


def drift_alarms(flights):
    """the reports with a sum over the limit"""
    return flights[drift_km(flights) > LIMIT_KM]
