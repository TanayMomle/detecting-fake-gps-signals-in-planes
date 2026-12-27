import numpy as np
import pandas as pd
import pytest

from drift_check import drift_alarms, drift_km


def flight(seconds, north_km, east_km=0, number=1):
    """a plane that claims 0 knots, so each step it makes is a miss. One degree is 111.195 km, at 60 degrees north half of that to the east"""
    return pd.DataFrame({
        "flight": number, "time": pd.Timestamp("2025-10-28") + pd.to_timedelta(seconds, unit="s"),
        "lat": 60 + np.array(north_km) / 111.195, "lon": 77 + np.array(east_km) * np.ones(len(seconds)) / 55.5975,
        "speed_kt": 0.0, "direction_deg": 0.0})


def test_steps_in_one_direction_add_up():
    # 0.1 km north every 10 seconds. After 50 seconds that is 0.5 km. After 200 seconds only 12 steps lie in the last 2 minutes
    seconds = np.arange(0, 201, 10)
    km = drift_km(flight(seconds, seconds / 100))
    assert km[0] == 0
    assert km[5] == pytest.approx(0.5, abs=1e-6)
    assert km[12] == pytest.approx(1.2, abs=1e-6)
    assert km[20] == pytest.approx(1.2, abs=1e-6)


def test_steps_in_all_directions_stay_small():
    # 0.1 km north, then back again. 20 steps add up to 0 or 0.1 km
    km = drift_km(flight(np.arange(0, 201, 10), [0, 0.1] * 10 + [0]))
    assert km.max() == pytest.approx(0.1, abs=1e-6)


def test_east_and_north_are_added_separately():
    # two steps of 0.3 km east and 0.4 km north are 0.6 and 0.8 km together, so 1 km
    km = drift_km(flight([0, 10, 20], [0, 0.4, 0.8], [0, 0.3, 0.6]))
    assert km.tolist() == pytest.approx([0, 0.5, 1.0], abs=1e-4)


def test_long_gap():
    # 60 seconds are allowed, 61 are not. The gap from 0 to 61 lies inside the 2 minutes of every report up to 120 seconds
    assert drift_km(flight([0, 60], [0, 1]))[1] == pytest.approx(1, abs=1e-6)
    km = drift_km(flight([0, 61, 110, 120, 160, 181], [0, 1, 1, 1, 1, 1.5]))
    assert np.isnan(km).tolist() == [False, True, True, True, False, False]
    assert km[5] == pytest.approx(0.5, abs=1e-6)


def test_pair_without_speed_is_left_out():
    # the plane moves 1 km in each step, but the steps to and from the second report have no speed
    reports = flight([0, 10, 20, 30], [0, 1, 2, 3])
    reports.loc[1, "speed_kt"] = None
    assert drift_km(reports).tolist() == pytest.approx([0, 0, 0, 1], abs=1e-6)


def test_each_flight_starts_again():
    # the second flight begins 5 km away and doesn't move
    both = pd.concat([flight([0, 10], [0, 1]), flight([20, 30], [5, 5], number=2)], ignore_index=True)
    assert drift_km(both).tolist() == pytest.approx([0, 1, 0, 0], abs=1e-6)


def test_drift_alarms():
    # 0.5 km every 10 seconds. After 110 seconds the sum is 5.5 km, after 120 seconds 6 km, and that is over 5.63
    seconds = np.arange(0, 131, 10)
    assert len(drift_alarms(flight(seconds[:12], seconds[:12] / 20))) == 0
    assert drift_alarms(flight(seconds, seconds / 20)).time.dt.minute.tolist() == [2, 2]
    # a jump of 5.62 km is allowed and one of 5.64 km isn't
    assert len(drift_alarms(flight([0, 10], [0, 5.62]))) == 0
    assert len(drift_alarms(flight([0, 10], [0, 5.64]))) == 1
