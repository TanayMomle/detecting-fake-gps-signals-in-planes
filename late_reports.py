"""Looks for late time stamps behind alarms. A late report lies on the plane's own path, only at the wrong time."""
import pandas as pd

from claimed_speed import KNOTS_TO_KMH
from clock_error import ACROSS_KM_PER_SECOND, START_ACROSS_KM
from distance import distance_km
from miss_check import FINAL_FACTOR, over_limit

# below this a report can look late only because the numbers are rounded
FEWEST_KM = 1
# the drift check adds up the misses of 2 minutes, so a late report can cause an alarm that long
WINDOW = pd.Timedelta(minutes=2)


def on_its_path(misses):
    """True for each miss with no more room to the side than the miss check gives a clock error. The seconds don't matter here"""
    return misses.across_km <= START_ACROSS_KM + ACROSS_KM_PER_SECOND * misses.seconds


def path_table(misses, numbers):
    """one row for each of these flights with its misses over the limit: how many seconds off, how far to the side

    A flight without such a miss gets an empty row. That happens when only the drift check gave the alarm.
    """
    over = over_limit(misses[misses.flight.isin(numbers)], FINAL_FACTOR)
    over = over.assign(seconds_off=over.along_seconds.abs(), stays=on_its_path(over))
    table = over.groupby("flight").agg(seconds_off=("seconds_off", "max"), km_to_the_side=("across_km", "max"), stays_on_its_path=("stays", "all"))
    return table.reindex(numbers)


def stood_still(flights):
    """True for each report that came less than half as far as its speed needs, and at least 1 km too short"""
    before = flights.shift()
    hours = (flights.time.diff().dt.total_seconds() / 3600).where(flights.flight == before.flight)
    # one of the two speeds is often missing
    knots = (flights.speed_kt.fillna(before.speed_kt) + before.speed_kt.fillna(flights.speed_kt)) / 2
    needed = knots * KNOTS_TO_KMH * hours
    moved = distance_km(before.lat, before.lon, flights.lat, flights.lon)
    return (moved < needed / 2) & (needed - moved >= FEWEST_KM)


def stood_still_before(flights, alarms):
    """for each flight: did the plane seem to stand still at most 2 minutes before every one of its alarms"""
    still = flights.loc[stood_still(flights), ["flight", "time"]].assign(still=True)
    alarms = alarms[["flight", "time"]].sort_values("time")
    joined = pd.merge_asof(alarms, still.sort_values("time"), on="time", by="flight", tolerance=WINDOW)
    return joined.still.notna().groupby(joined.flight).all()
