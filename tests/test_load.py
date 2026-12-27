import pandas as pd
import pytest

from load import cut_into_flights, read_reports

DAY = pd.Timestamp("2025-11-02")
DELHI, MUMBAI = (28.5665, 77.1031), (19.09, 72.87)


def plane(seconds, icao="800001", place=DELHI):
    return pd.DataFrame({"icao": icao, "time": DAY + pd.to_timedelta(seconds, unit="s"), "lat": place[0], "lon": place[1]})


def steps(count, step, start=0):
    return [start + i * step for i in range(count)]


def write_day(folder, times):
    path = folder / "2025-11-02.parquet"
    pd.DataFrame({
        "icao": "800001", "type": "A20N", "time": times, "lat": 2856650, "lon": 7710310, "height_ft": 1200,
        "speed_kt": 1405, "direction_deg": 2755, "gps_height_ft": 1300, "nic": 8, "nac_p": 9,
    }).to_parquet(path)
    return path


def test_real_units(tmp_path):
    # 2025-11-02 00:00:00 UTC is 1762041600 seconds after 1 January 1970, 13.92 seconds later is 176204161392
    report = read_reports(write_day(tmp_path, [176204161392])).iloc[0]
    assert report.time == pd.Timestamp("2025-11-02 00:00:13.920")
    assert (report.lat, report.lon) == (28.5665, 77.1031)
    assert (report.height_ft, report.speed_kt, report.direction_deg, report.gps_height_ft) == (1200, 140.5, 275.5, 1300)
    assert (report.nic, report.nac_p) == (8, 9)


def test_only_the_utc_day(tmp_path):
    # one step before midnight, midnight, the last step of the day, the next midnight (86400 seconds later)
    times = [176204159999, 176204160000, 176212799999, 176212800000]
    assert len(read_reports(write_day(tmp_path, times))) == 2


def test_silence_of_exactly_15_minutes_stays_one_flight():
    first = steps(40, 10)  # ends at 390
    assert cut_into_flights(plane(first + steps(40, 10, 390 + 900))).flight.nunique() == 1
    assert cut_into_flights(plane(first + steps(40, 10, 390 + 900.01))).flight.nunique() == 2


def test_fewest_reports():
    # 30 reports every 20 seconds last 580 seconds, so only the number of reports decides
    assert len(cut_into_flights(plane(steps(30, 20)))) == 30
    assert len(cut_into_flights(plane(steps(29, 20)))) == 0


def test_shortest_flight():
    # 31 reports every 10 seconds last exactly 300 seconds
    assert len(cut_into_flights(plane(steps(31, 10)))) == 31
    assert len(cut_into_flights(plane(steps(30, 10) + [299.99]))) == 0


def test_two_planes_are_two_flights():
    both = pd.concat([plane(steps(40, 10)), plane(steps(40, 10), icao="800002")], ignore_index=True)
    assert cut_into_flights(both).groupby("flight").icao.unique().str[0].tolist() == ["800001", "800002"]


def test_airport_comes_from_the_first_report():
    trip = pd.concat([plane(steps(5, 10)), plane(steps(60, 10, 50), place=MUMBAI)], ignore_index=True)
    assert cut_into_flights(trip).airport.unique().tolist() == ["Delhi"]


def test_missing_file_says_what_to_do():
    with pytest.raises(SystemExit, match="fetch.py"):
        read_reports("data/1999-01-01.parquet")
