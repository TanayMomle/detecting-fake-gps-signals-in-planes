import numpy as np
import pandas as pd

from all_checks import before_the_end, caught_of, run_checks


def flight(number, north_km):
    # a plane that stands still, with a report every 10 seconds, moved north by so many km
    return pd.DataFrame({
        "icao": "800000", "type": "A320", "flight": number, "airport": "Delhi",
        "time": pd.Timestamp("2025-10-29") + pd.to_timedelta(np.arange(len(north_km)) * 10, unit="s"),
        "lat": 28.0 + np.array(north_km) / 111.195, "lon": 77.0, "height_ft": 3000, "speed_kt": 0.0, "direction_deg": 90.0,
        "fake": np.array(north_km) > 0})


# flight 1 moves by 30 km for three reports, flight 2 by 3 km, and flight 3 stays where it is
FLIGHTS = pd.concat([flight(1, [0, 30, 30, 30, 0]), flight(2, [0, 3, 3, 3, 0]), flight(3, [0, 0, 0, 0, 0])], ignore_index=True)


def test_run_checks():
    # 30 km in 10 seconds is a big jump. 3 km is only over the 1.37 km of the miss check
    found = run_checks(FLIGHTS)
    assert found["jump_rule"].flight.tolist() == [1, 1]
    assert found["miss_check"].flight.tolist() == [1, 1, 2, 2]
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


def test_caught_of():
    # the jump rule catches 1 of 3 flights and the miss check 2 of 3
    caught = caught_of(run_checks(FLIGHTS), 3, 100)
    assert {check: round(share, 1) for check, share in caught.items()} == {"jump_rule": 33.3, "miss_check": 66.7}
