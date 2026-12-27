import pandas as pd

from coverage import count_day, count_hours

DAY = pd.Timestamp("2025-11-02")


def day_with_three_planes():
    """two planes at Delhi in hour 3, and one that flies from Delhi (hour 5) to Mumbai (hour 7)"""
    rows = [("800001", 3 * 3600 + i * 10, 28.5665, 77.1031) for i in range(40)]
    rows += [("800002", 3 * 3600 + i * 10, 28.5665, 77.1031) for i in range(20)]  # too few reports for a flight
    rows += [("800003", 5 * 3600 + i * 10, 28.5665, 77.1031) for i in range(40)]
    rows += [("800003", 7 * 3600 + i * 10, 19.09, 72.87) for i in range(50)]
    reports = pd.DataFrame(rows, columns=["icao", "seconds", "lat", "lon"])
    return reports.assign(time=DAY + pd.to_timedelta(reports.seconds, unit="s"))


def test_hours():
    hours = count_hours(day_with_three_planes()).set_index(["airport", "hour_utc"])
    assert len(hours) == 6 * 24
    assert hours.loc[("Delhi", 3)].tolist() == [2, 60, "data"]
    assert hours.loc[("Delhi", 5)].tolist() == [1, 40, "data"]
    assert hours.loc[("Mumbai", 7)].tolist() == [1, 50, "data"]
    assert hours.loc[("Delhi", 4)].tolist() == [0, 0, "no data"]
    assert (hours.state == "data").sum() == 3


def test_day():
    day = count_day(day_with_three_planes()).set_index("airport")
    # planes, reports, flights
    assert day.loc["Delhi"].tolist() == [3, 100, 2]
    assert day.loc["Mumbai"].tolist() == [1, 50, 1]
    assert day.loc["Chennai"].tolist() == [0, 0, 0]
    assert day.loc["all"].tolist() == [3, 150, 3]
