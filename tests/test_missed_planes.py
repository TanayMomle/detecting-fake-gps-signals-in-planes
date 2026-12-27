import numpy as np
import pandas as pd

from missed_planes import first_wrong, km_to_places, missed_facts, missed_table, near_places

PLACES = pd.DataFrame({"lat": [29.0, 28.0, 30.0], "lon": [77.0, 77.0, 77.0]})


def reports(*rows):
    """time in UTC, latitude, GPS height. The pressure height is always 10,000 ft"""
    table = pd.DataFrame(rows, columns=["icao", "time", "lat", "gps_height_ft"])
    return table.assign(time=pd.to_datetime("2025-11-02 " + table.time), lon=77.0, height_ft=10000)


def test_first_wrong():
    # 10:30 UTC is 16:00 in India. The report before came at 10:28 without a GPS height, the last normal one at 10:10
    plane = reports(("a", "10:00:00", 28.5, 10000), ("a", "10:10:00", 28.5, 10100), ("a", "10:28:00", 28.5, None),
                    ("a", "10:30:00", 29.0, 6850), ("a", "10:31:00", 29.0, 6850))
    assert first_wrong(plane) == {"first_wrong_india": "16:00:00", "wrong_reports": 2, "silent_minutes": 2, "minutes_since_normal": 20}


def test_first_wrong_without_an_earlier_report():
    answer = first_wrong(reports(("a", "10:30:00", 29.0, 6850)))
    assert np.isnan(answer["silent_minutes"]) and np.isnan(answer["minutes_since_normal"])


def test_km_to_places():
    # one degree of latitude is 6,371 km * pi / 180 = 111.2 km. The plane was at 28.0 and at 28.9, so 0.1 degree from place 1
    km = km_to_places(reports(("a", "10:00:00", 28.0, 0), ("a", "10:10:00", 28.9, 0)), PLACES)
    assert km.loc["a"].tolist() == [11.1, 0, 122.3]


def test_missed_table():
    # plane a claims place 1 only with its wrong height. Plane b isn't asked for
    table = reports(("a", "10:00:00", 28.0, 10000), ("a", "10:30:00", 29.0, 6850), ("b", "10:00:00", 28.0, 6850))
    missed = missed_table(table, table.iloc[:1], {"a"}, {"a"}, PLACES)
    assert missed.icao.tolist() == ["a"]
    assert missed.loc[0, ["silent_minutes", "wrong_in_a_flight", "jump_in_a_short_piece", "km_to_place_1"]].tolist() == [30, False, True, 0]
    # its normal report was right at place 2, one degree away from the wrong one, and must not count
    assert missed.loc[0, "km_to_place_2"] == 111.2


def test_near_places():
    # plane 1 is near place 1, plane 2 near places 2 and 3 (exactly 25 km counts), plane 3 near none
    km = pd.DataFrame({"km_to_place_1": [3.0, 80, 80], "km_to_place_2": [70.0, 9, 26], "km_to_place_3": [30.0, 25, 60]})
    assert near_places(km) == {"place 1": 1, "place 2": 1, "place 3": 1, "place 1 or 3": 2, "any place": 2}


def test_missed_facts():
    # six planes: new that day, silent for 20 minutes, 2 minutes after a normal height, 1 minute after one,
    # one that had a report 1 minute before, but no normal height that day, and one silent for exactly 15 minutes
    missed = pd.DataFrame({
        "silent_minutes": [np.nan, 20, 2, 1, 1, 15], "minutes_since_normal": [np.nan, 20, 2, 1, np.nan, 15],
        "wrong_in_a_flight": [True, False, False, True, True, True], "jump_in_a_short_piece": [False, True, False, False, False, False]})
    assert list(missed_facts(missed).values()) == [6, 1, 1, 4, 3, 2, 1, 2, 1]
