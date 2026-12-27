import numpy as np
import pandas as pd
import pytest

import fake_results
from fake_results import fake_groups, highest_sums, join_days


def test_join_days():
    # flight 1 of both days are two different flights
    days = {"2025-10-29": pd.DataFrame({"flight": [1, 1, 3]}), "2025-11-06": pd.DataFrame({"flight": [1, 2]})}
    flights = join_days(days)
    assert flights.flight.tolist() == [0, 0, 1, 2, 3]
    assert flights.day.tolist() == ["2025-10-29"] * 3 + ["2025-11-06"] * 2


def test_highest_sums():
    # flight 4 goes 2 km north and back, flight 9 goes 1 km north. Nobody claims a speed, so each step is a miss
    flights = pd.DataFrame({
        "flight": [4, 4, 4, 9, 9], "time": pd.Timestamp("2025-10-28") + pd.to_timedelta([0, 10, 20, 0, 10], unit="s"),
        "lat": [28, 28 + 2 / 111.195, 28, 28, 28 + 1 / 111.195], "lon": 77.0, "speed_kt": 0.0, "direction_deg": 0.0})
    assert highest_sums(flights).to_dict() == pytest.approx({4: 2, 9: 1}, abs=1e-4)


def test_fake_groups(monkeypatch):
    # 2 kinds and 10 sizes are 20 groups. Here each has 2 fakes in 3 flights of 10 minutes
    monkeypatch.setattr(fake_results, "FAKES", 2)
    flights = pd.concat([pd.DataFrame({"flight": number, "time": pd.Timestamp("2025-10-29") + pd.to_timedelta(np.arange(0, 601, 10), unit="s"),
                                       "lat": 28.0, "lon": 77.0}) for number in range(3)], ignore_index=True)
    first, again, other = (list(fake_groups(flights, seed)) for seed in (1, 1, 2026))
    assert len(first) == 20
    assert first[0][0] == {"kind": "jump", "size_km": 0.5, "fakes": 2} and first[-1][0] == {"kind": "drift", "size_km": 80, "fakes": 2}
    assert all(a.equals(b) for (_, a), (_, b) in zip(first, again))
    assert not any(a.equals(b) for (_, a), (_, b) in zip(first, other))
