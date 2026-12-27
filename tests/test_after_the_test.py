import pandas as pd
import pytest

import after_the_test
from after_the_test import describe_airport_day, flights_off_path, join_tables, late_flights, main, planes_with_wrong_height
from distance import AIRPORTS


def at(*times):
    return pd.to_datetime([f"2026-11-18 {time}" for time in times])


# plane a flies twice, flight 4 has no alarm. Flight 3 doesn't move for 40 seconds, the others have one report
FLIGHTS = pd.DataFrame({
    "flight": [1, 2, 3, 3, 4], "icao": ["a", "b", "a", "a", "c"], "type": ["A20N", "B738", "A20N", "A20N", None], "airport": "Hyderabad",
    "time": at("10:00:00", "10:30:00", "12:00:00", "12:00:40", "13:00:00"), "lat": 17.0, "lon": 78.0, "speed_kt": 486.0})
FOUND = pd.DataFrame({"flight": [1, 2, 3, 3], "time": at("10:00:00", "10:30:00", "12:01:00", "12:01:30")})
# after 10 seconds the limit is 1.37 km, and 0.55 km to the side are allowed
MISSES = pd.DataFrame({"flight": [1, 2, 3], "airport": "Hyderabad", "seconds": 10, "km": [10, 12, 9],
                       "along_seconds": [-40, 50, 20], "across_km": [0.1, 0.2, 8.0]})


def heights(icao, time, gps_height_ft):
    """reports near Hyderabad, the pressure height is always 10,000 ft"""
    return pd.DataFrame({"icao": icao, "type": "A20N", "time": at(*time), "lat": 17.2, "lon": 78.4, "height_ft": 10000, "gps_height_ft": gps_height_ft})


def test_describe_airport_day():
    # 10:00 UTC is 15:30 in India. Planes a and b have an alarm within one hour. The middle of 40, 50 and 20 seconds is 40.
    # Plane b has a wrong height, plane c too, but c has no alarm
    reports = heights(["a", "b", "c"], ["10:00:00", "10:30:00", "13:00:00"], [10500, 6850, 6850])
    assert describe_airport_day(reports, FLIGHTS, MISSES, FOUND) == {
        "planes": 2, "flights": 3, "busiest_hour_india": "2026-11-18 15:30", "planes_in_that_hour": 2, "flights_on_their_path": 2,
        "middle_seconds_off": 40, "middle_km_to_the_side": 0.2, "planes_with_a_wrong_gps_height": 1}


def test_flights_off_path():
    # only flight 3 has a miss to the side. 12:01:00 UTC is 17:31 in India, and it stood still 20 seconds before
    table = flights_off_path(FLIGHTS, MISSES, FOUND)
    assert table.to_dict("records") == [{
        "airport": "Hyderabad", "icao": "a", "type": "A20N", "first_alarm_india": "2026-11-18 17:31:00", "seconds_off": 20,
        "km_to_the_side": 8, "stood_still_before": True}]


def test_planes_with_wrong_height():
    # plane b goes wrong 2 minutes after a normal height, at 16:02 in India. Plane a stays normal
    reports = heights(["a", "b", "b", "b"], ["10:00:00", "10:30:00", "10:32:00", "10:33:00"], [10500, 10500, 6850, 6850])
    assert planes_with_wrong_height(reports, FLIGHTS, FOUND) == [{
        "icao": "b", "type": "A20N", "airport": "Hyderabad", "first_wrong_india": "16:02:00", "wrong_reports": 2,
        "silent_minutes": 2, "minutes_since_normal": 2, "caught": True}]
    assert not planes_with_wrong_height(reports, FLIGHTS, FOUND[FOUND.flight != 2])[0]["caught"]


def test_late_flights():
    # flight 1 is late twice and counts once. Flight 2 is 30 seconds off, a clock error that the miss check ignores. Flight 3 left its path
    misses = pd.DataFrame({"flight": [1, 1, 2, 3], "airport": ["Hyderabad", "Hyderabad", "Hyderabad", "Delhi"], "seconds": 10, "km": 9,
                           "along_seconds": [-40, 40, 30, 40], "across_km": [0.1, 0.1, 0.1, 8.0]})
    assert late_flights(misses) == {airport: int(airport == "Hyderabad") for airport in AIRPORTS}


def test_join_tables(tmp_path):
    parts = [{"late_flights": [{"Delhi": 1}]}, {"late_flights": []}, {"late_flights": [{"Delhi": 2}, {"Delhi": 3}]}]
    files = [tmp_path / f"2026-11-{day}.parquet" for day in (16, 17, 18)]
    assert join_tables("late_flights", files, parts).to_numpy().tolist() == [["2026-11-16", 1], ["2026-11-18", 2], ["2026-11-18", 3]]


def test_without_the_closed_days(tmp_path, monkeypatch):
    monkeypatch.setattr(after_the_test, "CLOSED_DAYS", tmp_path)
    with pytest.raises(SystemExit, match="Unzip fresh-days.zip"):
        main()
