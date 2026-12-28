import pandas as pd
import pytest

from distance import AIRPORTS, distance_km
from jump_rule import find_jumps
from map_data import km_east_north, last_reports, mark_wrong, pictures

T = pd.Timestamp("2025-11-02 12:00")


def test_km_east_and_north():
    # Delhi airport is at 28.5665, 77.1031, and one degree is 2 x pi x 6371 / 360 = 111.195 km
    # one degree further north and east: 111.195 km north, and the cosine of 29.0665 degrees is 0.87406,
    # so 111.195 x 0.87406 = 97.19 km east
    assert km_east_north(29.5665, 78.1031) == pytest.approx((97.19, 111.195), abs=0.005)
    # half a degree south and 0.1 degrees west: the cosine of 28.3165 degrees is 0.88034
    assert km_east_north(28.0665, 77.0031) == pytest.approx((-9.789, -55.597), abs=0.005)


def test_the_flat_map_keeps_the_distance():
    # a corner of the map, about 150 km from the airport
    east, north = km_east_north(29.52, 78.19)
    assert (east**2 + north**2) ** 0.5 == pytest.approx(distance_km(29.52, 78.19, *AIRPORTS["Delhi"]), abs=0.1)


def reports_at(*places, icao="800001"):
    """one plane at these minutes and latitudes, all at longitude 77"""
    minutes, lats = zip(*places)
    return pd.DataFrame({"icao": icao, "type": "A20N", "time": [T + pd.Timedelta(minutes=m) for m in minutes], "lat": lats, "lon": 77.0,
                         "height_ft": 3000, "speed_kt": 200.0, "direction_deg": 90.0})


def wrong_of(reports, *sides):
    return mark_wrong(reports, find_jumps(reports).assign(wrong_side=list(sides)))


def test_wrong_from_the_jump_until_the_jump_back():
    # one degree is 111 km, so 28.0 to 28.5 in a minute is a jump of 55.6 km, and so is the way back
    found = wrong_of(reports_at((0, 28.0), (1, 28.5), (2, 28.51), (3, 28.02), (4, 28.03)), "2", "1")
    assert found.wrong.tolist() == [False, True, True, False, False]
    # the line on the map starts at the last place before the jump
    assert found.good_lat.tolist() == [28.0, 28.0, 28.0, 28.02, 28.03]


def test_a_jump_with_an_unknown_side_is_not_called_wrong():
    assert wrong_of(reports_at((0, 28.0), (1, 28.5), (2, 28.51)), "unknown").wrong.tolist() == [False] * 3
    # it also ends a wrong position, because then nobody knows any more
    assert wrong_of(reports_at((0, 28.0), (1, 28.5), (2, 29.0)), "2", "unknown").wrong.tolist() == [False, True, False]


def test_a_second_jump_to_a_wrong_place_stays_wrong():
    found = wrong_of(reports_at((0, 28.0), (1, 28.5), (2, 29.0)), "2", "2")
    assert found.wrong.tolist() == [False, True, True]
    assert found.good_lat.tolist() == [28.0] * 3


def test_a_silence_of_15_minutes_ends_it():
    # 14.9 minutes after the jump the plane still counts as wrong, 15 minutes after it no more
    assert wrong_of(reports_at((0, 28.0), (1, 28.5), (15.9, 28.5)), "2").wrong.tolist() == [False, True, True]
    assert wrong_of(reports_at((0, 28.0), (1, 28.5), (16, 28.5)), "2").wrong.tolist() == [False, True, False]


def test_a_wrong_plane_does_not_make_the_next_plane_wrong():
    both = pd.concat([reports_at((0, 28.0), (1, 28.5)), reports_at((2, 28.5), (3, 28.51), icao="800002")], ignore_index=True)
    found = wrong_of(both, "2")
    assert found.wrong.tolist() == [False, True, False, False]
    assert found.good_lat.tolist() == [28.0, 28.0, 28.5, 28.51]


def seconds(number):
    return T + pd.Timedelta(seconds=number)


def two_planes():
    """one plane reports after 0, 20 and 35 seconds, the other one after 5 seconds"""
    return pd.DataFrame({"icao": ["800001", "800001", "800001", "800002"], "time": [seconds(s) for s in (0, 20, 35, 5)], "lat": [28.0, 28.1, 28.2, 29.0]})


def test_a_plane_is_drawn_at_its_last_report():
    assert last_reports(two_planes(), seconds(34)).lat.tolist() == [28.1, 29.0]
    # a report of this very moment counts, a later one doesn't
    assert last_reports(two_planes(), seconds(35)).lat.tolist() == [28.2, 29.0]
    assert last_reports(two_planes(), seconds(4)).lat.tolist() == [28.0]


def test_a_report_is_drawn_for_60_seconds():
    assert last_reports(two_planes(), seconds(65)).lat.tolist() == [28.2, 29.0]
    assert last_reports(two_planes(), seconds(65.01)).lat.tolist() == [28.2]
    assert last_reports(two_planes(), seconds(95.01)).empty


def test_one_picture_every_10_seconds():
    found = pictures(two_planes(), seconds(0), seconds(30))
    # at 0 one plane, at 10, 20 and 30 both
    assert found.picture.tolist() == [0, 1, 1, 2, 2, 3, 3]
    assert found.lat.tolist() == [28.0, 28.0, 29.0, 28.1, 29.0, 28.1, 29.0]
    # an hour has 3,600 / 10 = 360 steps, so 361 pictures
    assert pictures(reports_at(*[(m, 28.0) for m in range(61)]), seconds(0), seconds(3600)).picture.max() == 360
