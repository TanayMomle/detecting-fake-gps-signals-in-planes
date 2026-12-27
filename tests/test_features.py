import pandas as pd
import pytest

from features import pair_numbers


def reports(seconds, north_km, speed_kt, direction_deg=0.0, flight=1):
    return pd.DataFrame({
        "icao": "800001", "airport": "Delhi", "flight": flight, "time": pd.Timestamp("2025-10-22") + pd.to_timedelta(seconds, unit="s"),
        "lat": [28 + km / 111.195 for km in north_km], "lon": 77.0, "speed_kt": speed_kt, "direction_deg": direction_deg,
        "height_ft": [4900.0 + 100 * i for i in range(len(seconds))]})


def test_one_pair_by_hand():
    # north with 200 and then 220 knots. The mean of 210 knots is 388.92 km/h, so 1.0803 km in 10 seconds.
    # The plane claims 3 km, so the miss is 1.9197 km. For 3 km in 10 seconds it needs 1,080 km/h
    pair = pair_numbers(reports([0, 10], [0, 3], [200.0, 220.0]))
    assert pair.index.tolist() == [1]
    assert pair.iloc[0].to_dict() == pytest.approx({
        "gap_seconds": 10, "moved_km": 3, "miss_km": 1.9197, "miss_km_per_second": 0.19197, "needed_kmh": 1080,
        "speed_change_kt": 20, "speed_change_kt_per_second": 2, "direction_change_deg": 0, "sum_of_misses_km": 1.9197,
        "speed_kt": 220, "height_ft": 5000}, rel=1e-3)


def test_turns_take_the_short_way():
    # from 350 to 10 degrees is 20, from 10 to 300 is 70, from 300 to 120 is 180
    pairs = pair_numbers(reports([0, 10, 20, 30], [0, 0, 0, 0], 0.0, [350.0, 10.0, 300.0, 120.0]))
    assert pairs.direction_change_deg.tolist() == [20, 70, 180]


def test_empty_numbers():
    # the second report has no speed, the third comes in the same moment, the fourth after 61 seconds
    pairs = pair_numbers(reports([0, 10, 10, 71], [0, 1, 2, 3], [0.0, None, 0.0, 0.0]))
    assert pairs.moved_km.tolist() == pytest.approx([1, 1, 1], abs=1e-4)
    assert pairs.miss_km.isna().tolist() == [True, True, False]
    assert pairs.needed_kmh.isna().tolist() == [False, True, False]
    # the sum of the misses is empty after a gap of more than 60 seconds
    assert pairs.sum_of_misses_km.isna().tolist() == [False, False, True]


def test_sum_after_a_gap():
    # 1 km after 60 seconds counts. After 61, 120 and 121 seconds the sum is empty
    assert pair_numbers(reports([0, 60], [0, 1], 0.0)).sum_of_misses_km.tolist() == pytest.approx([1], abs=1e-4)
    for gap in (61, 120, 121):
        assert pair_numbers(reports([0, gap], [0, 1], 0.0)).sum_of_misses_km.isna().tolist() == [True]


def test_no_pair_between_two_flights():
    both = pd.concat([reports([0, 10], [0, 0], 0.0), reports([20, 30], [5, 5], 0.0, flight=2)], ignore_index=True)
    pairs = pair_numbers(both)
    assert pairs.index.tolist() == [1, 3]
    assert pairs.moved_km.tolist() == [0, 0]


def test_outside_checks_are_left_out():
    flights = reports([0, 10], [0, 0], 0.0).assign(gps_height_ft=1.0, nic=8, nac_p=8)
    assert pair_numbers(flights).shape == (1, 11)
    assert not {"gps_height_ft", "nic", "nac_p"} & set(pair_numbers(flights))
