import numpy as np
import pandas as pd

from distance import distance_km
from training_fakes import fake_pairs, put_fakes


def flights(count):
    # planes that stand still for 10 minutes and send a report every 10 seconds
    times = pd.Timestamp("2025-10-22") + pd.to_timedelta(np.arange(0, 601, 10), unit="s")
    return pd.concat([pd.DataFrame({"flight": number, "time": times, "lat": 28.0, "lon": 77.0}) for number in range(count)], ignore_index=True)


def test_half_of_the_flights_get_a_fake():
    # of 9 flights 4 get a fake: 2 jumps and 2 drifts. All 9 stay in the table
    copies = put_fakes(flights(9), np.random.default_rng(1))
    assert len(copies) == 9 * 61
    with_fake = copies.groupby("flight").fake.any()
    assert with_fake.sum() == 4
    assert copies.drop_duplicates("flight").kind.value_counts().to_dict() == {"jump": 2, "drift": 2}
    assert copies.kind.notna().groupby(copies.flight).any().equals(with_fake.rename("kind"))


def test_sizes():
    # in a jump all reports are moved by the full size. From 0.3 to 80 km the middle on a log scale is the root of 0.3 x 80, 4.9 km
    copies = put_fakes(flights(1200), np.random.default_rng(1))
    jumps = copies[copies.fake & (copies.kind == "jump")].drop_duplicates("flight")
    sizes = distance_km(28.0, 77.0, jumps.lat, jumps.lon)
    assert len(sizes) == 300
    assert 0.29 < sizes.min() < 0.4 and 60 < sizes.max() < 80.5
    assert 3.5 < sizes.median() < 6.5


def test_fake_pairs():
    # flight 1 jumps for 3 reports, flight 2 drifts for 3 reports, flight 3 has no fake
    copies = pd.DataFrame({
        "flight": [1] * 6 + [2] * 6 + [3] * 2, "kind": ["jump"] * 6 + ["drift"] * 6 + [None] * 2,
        "fake": [False, True, True, True, False, False] * 2 + [False] * 2})
    assert fake_pairs(copies).tolist() == [False, True, False, False, True, False] + [False, True, True, True, True, False] + [False] * 2
