"""Finds the limits that leave an alarm in 1 of 2,000 flights."""
import numpy as np

from clock_error import is_clock_error
from miss_check import limit_km

# a quarter of the 2 in 1,000 that pass mark 3 allows
FLIGHTS_FOR_ONE_ALARM = 2000


def highest_without_alarm(highest, flights):
    """the highest value that gets no alarm when 1 of 2,000 flights may get one. highest holds the highest value of each flight"""
    return highest.sort_values(ascending=False).iloc[flights // FLIGHTS_FOR_ONE_ALARM]


def lowest_limit(highest, flights):
    """the smallest limit with two decimals that leaves an alarm in 1 of 2,000 flights"""
    return np.ceil(highest_without_alarm(highest, flights) * 100) / 100


def factor_for(misses, flights):
    """the number that turns the first limit for the miss into the final limit"""
    left = misses[~is_clock_error(misses)]
    return lowest_limit((left.km / limit_km(left.seconds)).groupby(left.flight).max(), flights)
