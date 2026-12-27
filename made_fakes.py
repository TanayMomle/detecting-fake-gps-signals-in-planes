"""Puts made fakes into copies of normal flights. Only the claimed position changes."""
import numpy as np

from miss_check import KM_PER_DEGREE

# what a made fake is, see pass_marks.md
FIRST_SECONDS = 30
SHORTEST_SECONDS, LONGEST_SECONDS = 60, 420
FEWEST_REPORTS = 4
# even a flight with little room finds a part long before this
MOST_TRIES = 10_000


def pick_part(seconds, rng):
    """random start and end of a fake. seconds holds the time of each report after the first one"""
    for _ in range(MOST_TRIES):
        start = rng.uniform(FIRST_SECONDS, seconds[-1])
        end = start + rng.uniform(SHORTEST_SECONDS, LONGEST_SECONDS)
        if end < seconds[-1] and np.sum((seconds >= start) & (seconds <= end)) >= FEWEST_REPORTS:
            return start, end
    raise ValueError("This flight has no room for a fake: no 4 reports lie within 7 minutes. Leave it out.")


def shift_km(kind, size, seconds, start, end):
    """how many km each report is moved. After the end it is 0 at once, for a jump and for a drift"""
    share = (seconds - start) / (end - start) if kind == "drift" else 1
    return np.where((seconds >= start) & (seconds <= end), size * share, 0)


def move(lat, lon, km, direction):
    """the positions moved by so many km. direction is in degrees, 0 is north and 90 is east"""
    angle = np.radians(direction)
    return (lat + km * np.cos(angle) / KM_PER_DEGREE,
            lon + km * np.sin(angle) / (KM_PER_DEGREE * np.cos(np.radians(lat))))


def add_fakes(flights, fakes, rng):
    """a copy of the flights with the fakes in it. fakes holds the kind and the size in km for each flight that gets one

    The new column fake is True for the moved reports.
    """
    copies = flights.reset_index(drop=True)
    seconds = (copies.time - copies.groupby("flight").time.transform("min")).dt.total_seconds().to_numpy()
    km, direction, fake = np.zeros(len(copies)), np.zeros(len(copies)), np.zeros(len(copies), dtype=bool)
    for flight, rows in copies.groupby("flight").indices.items():
        if flight not in fakes:
            continue
        kind, size = fakes[flight]
        start, end = pick_part(seconds[rows], rng)
        km[rows] = shift_km(kind, size, seconds[rows], start, end)
        fake[rows] = (seconds[rows] >= start) & (seconds[rows] <= end)
        direction[rows] = rng.uniform(0, 360)
    lat, lon = move(copies.lat, copies.lon, km, direction)
    return copies.assign(lat=lat, lon=lon, fake=fake)


def make_fakes(flights, kind, size, count, rng):
    """copies of so many different flights, each with one fake of the same kind and size"""
    chosen = rng.choice(flights.flight.unique(), count, replace=False)
    return add_fakes(flights[flights.flight.isin(chosen)], dict.fromkeys(chosen, (kind, size)), rng)
