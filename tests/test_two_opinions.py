import pandas as pd

from two_opinions import count_opinions, four_groups, opinions

DELHI, MUMBAI = (28.6, 77.1), (19.1, 72.9)


def test_opinions():
    # plane a flies at Delhi and later at Mumbai. Its height is wrong at Mumbai, its alarm belongs to the flight at Delhi
    # plane b has a wrong height in a single report that is no flight. Plane c is fine, so its flight 3 has no alarm
    reports = pd.DataFrame([("a", *DELHI, 5000, 5000), ("a", *MUMBAI, 5000, 1900), ("b", *DELHI, 5000, 1900), ("c", *DELHI, 5000, 5000)],
                           columns=["icao", "lat", "lon", "height_ft", "gps_height_ft"])
    flights = pd.DataFrame({"flight": [1, 2, 3], "icao": ["a", "a", "c"], "airport": ["Delhi", "Mumbai", "Delhi"]})
    planes = opinions(reports, flights, pd.DataFrame({"flight": [1, 1]})).set_index(["airport", "icao"])
    assert planes.loc[("Delhi", "a")].tolist() == [True, False]
    assert planes.loc[("Mumbai", "a")].tolist() == [False, True]
    assert planes.loc[("Delhi", "b")].tolist() == [False, True]
    assert planes.loc[("Delhi", "c")].tolist() == [False, False]
    assert len(planes) == 4


def planes(*rows):
    return pd.DataFrame(rows, columns=["airport", "icao", "caught", "wrong_height"])


def test_count_opinions():
    table = count_opinions(planes(("Delhi", "a", True, True), ("Delhi", "b", True, False), ("Mumbai", "a", False, False)),
                           ["Delhi", "Mumbai", "Chennai"]).set_index("airport")
    assert table.loc["Delhi"].tolist() == [2, 2, 1]
    assert table.loc["Mumbai"].tolist() == [1, 0, 0]
    assert table.loc["Chennai"].tolist() == [0, 0, 0]


def test_four_groups():
    # first day: 1 plane with both, 1 only caught, 2 with only a wrong height. The checks catch 1 of 3 wrong heights, 33.3 of 100
    # second day: 1 with both and 1 with neither, so 1 of 1. Both days: 2 of 4, so 50 of 100
    first = planes(("Delhi", "a", True, True), ("Delhi", "b", True, False), ("Delhi", "c", False, True), ("Delhi", "e", False, True))
    second = planes(("Delhi", "a", True, True), ("Delhi", "b", False, False))
    table = four_groups({"d1": first, "d2": second}).set_index("day")
    assert table.loc["d1"].tolist() == [1, 1, 2, 0, 33.3]
    assert table.loc["d2"].tolist() == [1, 0, 0, 1, 100]
    assert table.loc["all"].tolist() == [2, 1, 2, 1, 50]
