import numpy as np
import pandas as pd

from which_numbers import lost_catches


class NeedsMoved:
    """answers 1 for each pair that moved more than 5 km and looks at no other number"""

    def predict_proba(self, numbers):
        return np.column_stack([numbers.moved_km <= 5, numbers.moved_km > 5]).astype(float)


class AllTheSame:
    """gives every pair the same number, so that the answer after the mixing is known"""

    def __init__(self, number):
        self.number = number

    def permutation(self, numbers):
        return np.full(len(numbers), self.number)


def standing_plane(number, east_km):
    return pd.DataFrame({
        "icao": "800001", "airport": "Delhi", "flight": number, "time": pd.Timestamp("2025-10-29") + pd.to_timedelta([0, 10, 20, 30], unit="s"),
        "lat": 28.0, "lon": 77.0 + np.array([0, east_km, east_km, 0]) / 98.18, "speed_kt": 0.0, "direction_deg": 0.0, "height_ft": 3000.0,
        "fake": [False, True, True, False], "kind": "jump"})


# two planes jump by 9 km to the side and back, the third one only by 3 km
COPIES = pd.concat([standing_plane(1, 9), standing_plane(2, 9), standing_plane(3, 3)], ignore_index=True)


def test_only_the_number_that_the_model_uses_costs_catches():
    # with 0 km for every pair both catches are gone. The other 10 numbers cost nothing
    before, lost = lost_catches({"model 1": NeedsMoved()}, 0.5, COPIES, AllTheSame(0.0))
    assert before == 2
    assert len(lost) == 11
    assert lost.pop("moved_km") == 2
    assert set(lost.values()) == {0}


def test_alarms_on_normal_pairs_are_no_catches():
    # the fourth plane moves by 9 km as well, but nobody marked it as fake. So it is no catch, before and after the mixing
    normal = standing_plane(4, 9).assign(fake=False)
    before, lost = lost_catches({"model 1": NeedsMoved()}, 0.5, pd.concat([COPIES, normal], ignore_index=True), AllTheSame(9.0))
    # with 9 km for every pair flight 3 gets caught too, so 3 instead of 2 catches: minus 1 lost
    assert (before, lost["moved_km"]) == (2, -1)
