import pandas as pd

from judge import count_events, went_wrong

DELHI, MUMBAI = (28.6, 77.1), (19.1, 72.9)


def reports(*rows):
    # icao, time, feet between the two heights, place
    return pd.DataFrame([(icao, pd.Timestamp(f"2025-11-02 {time}"), *place, 5000, None if feet is None else 5000 + feet)
                         for icao, time, feet, place in rows], columns=["icao", "time", "lat", "lon", "height_ft", "gps_height_ft"])


def times(table):
    return table.time.dt.strftime("%H:%M:%S").tolist()


def test_a_plane_goes_wrong_here():
    # normal, then 3,000 ft too low 60 seconds later. The next wrong report is no new moment
    assert times(went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:01:00", -3000, DELHI), ("a", "10:02:00", -3150, DELHI)))) == ["10:01:00"]
    # 2,975 ft too low is still normal
    assert went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:01:00", -2975, DELHI))).empty


def test_at_most_15_minutes():
    assert times(went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:15:00", -3150, DELHI)))) == ["10:15:00"]
    assert went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:15:01", -3150, DELHI))).empty


def test_a_plane_that_arrives_with_a_wrong_height():
    # plane b is wrong from its first report on. The normal report just before it belongs to plane a
    assert went_wrong(reports(("a", "10:00:00", 200, DELHI), ("b", "10:01:00", -3150, DELHI), ("b", "10:02:00", -3150, DELHI))).empty
    # it gets normal at 10:03 and goes wrong again at 10:04, and that second time happens here
    assert times(went_wrong(reports(("b", "10:01:00", -3150, DELHI), ("b", "10:03:00", 200, DELHI), ("b", "10:04:00", -3150, DELHI)))) == ["10:04:00"]


def test_reports_without_a_height_are_skipped():
    # the last known height is the normal one from 10:00, 10 minutes before the wrong one
    assert times(went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:05:00", None, DELHI), ("a", "10:10:00", -3150, DELHI)))) == ["10:10:00"]
    # here the normal height is 16 minutes old. The report without a height doesn't make it younger
    assert went_wrong(reports(("a", "10:00:00", 200, DELHI), ("a", "10:05:00", None, DELHI), ("a", "10:16:00", -3150, DELHI))).empty


def test_count_events():
    # plane a goes wrong two times at Delhi and counts once. Plane b goes wrong at Mumbai, plane c nowhere
    first = reports(("a", "10:00:00", 200, DELHI), ("a", "10:01:00", -3150, DELHI), ("a", "10:02:00", 200, DELHI), ("a", "10:03:00", -3150, DELHI),
                    ("b", "10:00:00", 200, MUMBAI), ("b", "10:01:00", -3150, MUMBAI), ("c", "10:00:00", 200, DELHI))
    table = count_events({"2025-11-02": first, "2025-11-03": reports(("a", "10:00:00", 200, DELHI))})
    assert table.loc["2025-11-02"].tolist() == [1, 1, 0, 0, 0, 0]
    # a day without any wrong height is there too
    assert table.loc["2025-11-03"].tolist() == [0] * 6
