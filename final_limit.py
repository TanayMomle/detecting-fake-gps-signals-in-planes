"""Finds the one number that turns the first limit for the miss into the final limit."""
import numpy as np

from clock_error import is_clock_error
from miss_check import limit_km

# a quarter of the 2 in 1,000 that pass mark 3 allows
FLIGHTS_FOR_ONE_ALARM = 2000


def factor_for(misses, flights):
    """the smallest number with two decimals that leaves an alarm in 1 of 2,000 flights"""
    left = misses[~is_clock_error(misses)]
    times_limit = (left.km / limit_km(left.seconds)).groupby(left.flight).max().sort_values(ascending=False)
    # the first flight that may not get an alarm any more
    highest_without = times_limit.iloc[flights // FLIGHTS_FOR_ONE_ALARM]
    return np.ceil(highest_without * 100) / 100
