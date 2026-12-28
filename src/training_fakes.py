"""Puts fakes into the training flights and says which pairs of reports are fake."""
import numpy as np

from made_fakes import add_fakes

# the miss check gives no alarm under 0.34 km, so 0.3 km is a bit less than it can see. 80 km is the biggest size in the tests
SMALLEST_KM, BIGGEST_KM = 0.3, 80


def put_fakes(flights, rng):
    """half of the flights get one fake, half of these are jumps and half are drifts. The new column kind says which"""
    numbers = flights.flight.unique()
    chosen = rng.choice(numbers, len(numbers) // 2, replace=False)
    # even on a log scale: 1 to 2 km comes as often as 10 to 20 km
    sizes = np.exp(rng.uniform(np.log(SMALLEST_KM), np.log(BIGGEST_KM), len(chosen)))
    kinds = np.where(np.arange(len(chosen)) < len(chosen) // 2, "jump", "drift")
    copies = add_fakes(flights, dict(zip(chosen, zip(kinds, sizes))), rng)
    return copies.assign(kind=copies.flight.map(dict(zip(chosen, kinds))))


def fake_pairs(copies):
    """True for each report that makes a fake pair with the report before it

    That is the pair into the fake, the pair out of it, and in a drift also each pair inside. Inside a jump the plane moves normally.
    """
    # the first and the last report of a flight are never fake, so the flights can't get mixed up
    before = copies.fake.shift(fill_value=False)
    return (copies.fake != before) | (copies.fake & before & (copies.kind == "drift"))
