import pandas as pd

from jump_rule import count_planes, find_jumps, near

DAY = pd.Timestamp("2025-11-02")
DELHI, MUMBAI = (28.5665, 77.1031), (19.09, 72.87)
# one degree north is 2 x 3.14159 x 6371 / 360 = 111.195 km
KM_19_99, KM_20_02, KM_333_6 = 0.1798, 0.18, 3


def pair(seconds, degrees_north, icao=("800001", "800001"), start=DELHI):
    """two reports in a row, the second one further north"""
    return pd.DataFrame({
        "icao": icao, "type": "A20N", "time": DAY + pd.to_timedelta([0, seconds], unit="s"),
        "lat": [start[0], start[0] + degrees_north], "lon": start[1],
        "height_ft": 3000, "speed_kt": 200.0, "direction_deg": 90.0,
    })


def test_needed_speed():
    # 0.18 x 111.195 = 20.015 km. In 55 s that is 1310 km/h, in 56 s it is 1287 km/h
    assert len(find_jumps(pair(55, KM_20_02))) == 1
    assert len(find_jumps(pair(56, KM_20_02))) == 0


def test_more_than_20_km():
    assert len(find_jumps(pair(10, KM_19_99))) == 0
    assert len(find_jumps(pair(10, KM_20_02))) == 1


def test_less_than_15_minutes():
    # 3 x 111.195 = 333.6 km in 15 minutes is 1334 km/h, fast enough to be caught
    assert len(find_jumps(pair(899.99, KM_333_6))) == 1
    assert len(find_jumps(pair(900, KM_333_6))) == 0


def test_same_time():
    assert len(find_jumps(pair(0, KM_20_02))) == 1
    assert len(find_jumps(pair(0, KM_19_99))) == 0


def test_two_different_planes_are_no_jump():
    assert len(find_jumps(pair(10, KM_333_6, icao=("800001", "800002")))) == 0


def test_both_sides_are_kept():
    jump = find_jumps(pair(10, KM_20_02)).iloc[0]
    assert (jump.lat_1, jump.lat_2) == (28.5665, 28.7465)
    assert (jump.time_1, jump.time_2) == (DAY, DAY + pd.Timedelta(seconds=10))
    assert (round(jump.km, 2), jump.seconds) == (20.02, 10)


def test_near_needs_only_one_side():
    # 1.348 degrees north of Delhi is 149.9 km away, 1.350 degrees is 150.1 km
    far = DELHI[0] + 3
    jumps = pd.DataFrame({"lat_1": [DELHI[0] + 1.348, DELHI[0] + 1.350, far], "lat_2": [far, far, DELHI[0]]})
    jumps = jumps.assign(lon_1=DELHI[1], lon_2=DELHI[1])
    assert near(jumps, "Delhi").tolist() == [True, False, True]


def test_a_plane_counts_once_for_each_airport():
    from_delhi_to_mumbai = pair(10, 0)
    from_delhi_to_mumbai.loc[1, ["lat", "lon"]] = MUMBAI
    twice = pair(10, KM_20_02, icao=("800002", "800002"))
    day = pd.concat([from_delhi_to_mumbai, twice, twice], ignore_index=True)
    counts = count_planes(find_jumps(day))
    assert counts == {"Delhi": 2, "Mumbai": 1, "Bengaluru": 0, "Hyderabad": 0, "Kolkata": 0, "Chennai": 0, "all": 2}
