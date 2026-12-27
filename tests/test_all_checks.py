import numpy as np
import pandas as pd

from all_checks import before_the_end, both_ways, caught_of, run_checks


def flight(number, north_km):
    # a plane that stands still, with a report every 10 seconds, moved north by so many km
    return pd.DataFrame({
        "icao": "800000", "type": "A320", "flight": number, "airport": "Delhi",
        "time": pd.Timestamp("2025-10-29") + pd.to_timedelta(np.arange(len(north_km)) * 10, unit="s"),
        "lat": 28.0 + np.array(north_km) / 111.195, "lon": 77.0, "height_ft": 3000, "speed_kt": 0.0, "direction_deg": 90.0,
        "fake": np.array(north_km) > 0})


# flight 1 moves by 30 km for three reports and flight 2 by 3 km. Flight 3 stays where it is.
# Flight 4 drifts by 1 km in each step, until it is back after 6 km
FLIGHTS = pd.concat([
    flight(1, [0, 30, 30, 30, 0]), flight(2, [0, 3, 3, 3, 0]), flight(3, [0, 0, 0, 0, 0]),
    flight(4, [0, 1, 2, 3, 4, 5, 6, 0]),
], ignore_index=True)


def test_run_checks():
    # 30 km in 10 seconds is a big jump. 3 km is only over the 1.37 km of the miss check, and so are the 6 km back
    found = run_checks(FLIGHTS)
    assert found["jump_rule"].flight.tolist() == [1, 1]
    assert found["miss_check"].flight.tolist() == [1, 1, 2, 2, 4]
    # the drift check sees sums over 5.63 km: flight 1 while it is away, and flight 4 when it is 6 km away
    assert found["drift_check"].flight.tolist() == [1, 1, 1, 4]
    assert sorted(set(found["together"].flight)) == [1, 2, 4]
    # the way in is at the second report and the way back at the fifth
    assert found["jump_rule"].time.dt.second.tolist() == [10, 40]


def test_flights_of_one_plane_stay_apart():
    # both flights have the same plane id and the second one starts 25 km away, right after the first one
    apart = pd.concat([flight(1, [0, 0]), flight(2, [25, 25])], ignore_index=True)
    assert run_checks(apart)["jump_rule"].empty


def test_before_the_end():
    found = before_the_end(run_checks(FLIGHTS), FLIGHTS)
    assert found["jump_rule"].time.dt.second.tolist() == [10]
    assert found["miss_check"].flight.tolist() == [1, 2]
    # the drift is seen before the plane jumps back
    assert found["drift_check"].flight.tolist() == [1, 1, 1, 4]


def test_caught_of():
    # of 4 flights the jump rule catches 1, the miss check 3, the drift check 2, and all together catch 3
    assert caught_of(run_checks(FLIGHTS), 4, 100) == {"jump_rule": 25, "miss_check": 75, "drift_check": 50, "together": 75}


def test_both_ways():
    # the checks catch flights 1, 2 and 4, and only the miss check sees flight 2. The model catches 3.
    # So the old way has 1, 2 and 4, and the new way has 1, 3 and 4
    found = both_ways(run_checks(FLIGHTS), pd.DataFrame({"flight": [3, 3], "time": pd.Timestamp("2025-10-29 00:00:10")}))
    assert list(found) == ["jump_rule", "miss_check", "drift_check", "model", "old_way", "new_way"]
    assert set(found["old_way"].flight) == {1, 2, 4}
    assert set(found["new_way"].flight) == {1, 3, 4}
