import pandas as pd

from map_results import caught_planes, map_facts, picture_table

T = pd.Timestamp("2025-11-02 11:29:40")


def drawn():
    """a plane without a jump and a wrong one, 0.1 degrees or 11.1 km north of its last place before the jump"""
    return pd.DataFrame({"icao": ["800001", "800002"], "picture": 3, "moment": T, "lat": [28.5665, 28.6665], "lon": 77.1031,
                         "wrong": [False, True], "good_lat": [28.5665, 28.5665], "good_lon": 77.1031})


def test_the_picture_table_has_the_line_only_for_wrong_planes():
    table = picture_table(drawn())
    # India is 5 hours 30 minutes ahead
    assert table.time_india.tolist() == ["16:59:40"] * 2
    assert table[["km_east", "km_north"]].to_numpy().tolist() == [[0, 0], [0, 11.1]]
    assert table.good_km_north.isna().tolist() == [True, False]
    assert table.good_km_north[1] == 0


def test_the_tables_have_no_plane_ids():
    assert "icao" not in picture_table(drawn()).columns


def test_map_facts():
    places = pd.DataFrame({"lat": [28.6665, 30.0], "lon": 77.1031})
    # 800002 is wrong on the map but not caught, 800003 is caught but has no wrong position
    wrong_reports = pd.DataFrame({"icao": ["800002", "800002"], "lat": [28.6665, 28.67], "lon": 77.1031})
    facts = map_facts(drawn(), wrong_reports, {"800003"}, {"800002"}, places)
    assert list(facts.values()) == [2, 1, 0, 1, 1, 1, 2, 1, 0]
    assert list(map_facts(drawn(), wrong_reports, {"800002", "800003"}, {"800002"}, places).values()) == [2, 2, 1, 1, 1, 0, 2, 1, 0]


def test_caught_planes_counts_only_this_airport_and_time():
    # near Delhi for 10 minutes, one report every 10 seconds, with a jump of 1 degree north after 5 minutes
    minutes = [n / 6 for n in range(60)]
    reports = pd.DataFrame({"icao": "800001", "type": "A20N", "time": [T + pd.Timedelta(minutes=m) for m in minutes],
                            "lat": [28.6 + (n >= 30) for n in range(60)], "lon": 77.1, "height_ft": 3000, "gps_height_ft": 3000,
                            "speed_kt": 0.0, "direction_deg": 0.0})
    jump = T + pd.Timedelta(minutes=5)
    assert caught_planes(reports, "Delhi", jump, jump) == {"800001"}
    assert caught_planes(reports, "Delhi", T, T + pd.Timedelta(minutes=4)) == set()
    assert caught_planes(reports, "Mumbai", jump, jump) == set()
