import pandas as pd
import pytest

from fake_results import highest_sums, join_days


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
