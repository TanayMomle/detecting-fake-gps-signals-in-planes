"""Puts made fakes into copies of normal flights. Only the claimed position changes."""
import numpy as np

from miss_check import KM_PER_DEGREE

# what a made fake is, see pass_marks.md
FIRST_SECONDS = 30
SHORTEST_SECONDS, LONGEST_SECONDS = 60, 420
FEWEST_REPORTS = 4


def pick_part(seconds, rng):
    """random start and end of a fake. seconds holds the time of each report after the first one"""
    while True:
        start = rng.uniform(FIRST_SECONDS, seconds[-1])
        end = start + rng.uniform(SHORTEST_SECONDS, LONGEST_SECONDS)
        if end < seconds[-1] and np.sum((seconds >= start) & (seconds <= end)) >= FEWEST_REPORTS:
            return start, end


def shift_km(kind, size, seconds, start, end):
    """how many km each report is moved. After the end it is 0 at once, for a jump and for a drift"""
    share = (seconds - start) / (end - start) if kind == "drift" else 1
    return np.where((seconds >= start) & (seconds <= end), size * share, 0)


def move(lat, lon, km, direction):
    """the positions moved by so many km. direction is in degrees, 0 is north and 90 is east"""
    angle = np.radians(direction)
    return (lat + km * np.cos(angle) / KM_PER_DEGREE,
            lon + km * np.sin(angle) / (KM_PER_DEGREE * np.cos(np.radians(lat))))
