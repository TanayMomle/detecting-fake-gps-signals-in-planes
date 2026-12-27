"""Finds the one number that turns the first limit for the miss into the final limit."""
import numpy as np

from clock_error import is_clock_error
from miss_check import limit_km

# 1 flight in 2,000 may get an alarm. That is a quarter of what pass mark 3 allows, the other checks need room too
FLIGHTS_FOR_ONE_ALARM = 2000


def factor_for(misses, flights):
    """the smallest number with two decimals that leaves an alarm in 1 of 2,000 flights"""
    left = misses[~is_clock_error(misses)]
    times_limit = (left.km / limit_km(left.seconds)).groupby(left.flight).max().sort_values(ascending=False)
    # the first flight that may not get an alarm any more
    highest_without = times_limit.iloc[flights // FLIGHTS_FOR_ONE_ALARM]
    return np.ceil(highest_without * 100) / 100
