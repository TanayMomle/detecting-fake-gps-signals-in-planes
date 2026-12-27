import pandas as pd

from mark_days import busiest_hour, count_airport_days, days_unlike_the_judge, most_in_one_hour, wrong_days


def alarms(*rows):
    return pd.DataFrame([(icao, pd.Timestamp(f"2025-11-02 {time}")) for icao, time in rows], columns=["icao", "time"])


def test_most_in_one_hour():
    # from the first to the last alarm it is exactly 60 minutes. One second more is too long, then only two of them count
    assert most_in_one_hour(alarms(("a", "10:00:00"), ("b", "10:20:00"), ("c", "11:00:00"))) == 3
    assert most_in_one_hour(alarms(("a", "10:00:00"), ("b", "10:20:00"), ("c", "11:00:01"))) == 2
    # the hour doesn't have to start at a full hour
    assert most_in_one_hour(alarms(("a", "10:30:00"), ("b", "10:50:00"), ("c", "11:10:00"))) == 3
    # the rows don't have to be in order. These three alarms are hours apart
    assert most_in_one_hour(alarms(("a", "12:00:00"), ("b", "10:00:00"), ("c", "15:00:00"))) == 1
    # one plane with three alarms counts once
    assert most_in_one_hour(alarms(("a", "10:00:00"), ("a", "10:01:00"), ("a", "10:02:00"), ("b", "12:00:00"))) == 1


def test_busiest_hour():
    # the hour from 10:00 has only a and b, the one from 10:30 has b, c and d. From 11:20 it is 3 again, then the earlier hour counts
    start, planes = busiest_hour(alarms(("a", "10:00:00"), ("b", "10:30:00"), ("c", "11:20:00"), ("d", "11:25:00"), ("e", "11:31:00")))
    assert (start, planes) == (pd.Timestamp("2025-11-02 10:30"), 3)


def test_count_airport_days():
    # flights 1 and 2 are the same plane at Delhi, flight 3 is another plane there, flight 4 flies at Mumbai one day later
    flights = pd.DataFrame({
        "flight": [1, 1, 2, 3, 4], "icao": ["a", "a", "a", "b", "c"], "airport": ["Delhi"] * 4 + ["Mumbai"],
        "day": ["2025-11-01"] * 4 + ["2025-11-02"]})
    found = pd.DataFrame({"flight": [1, 1, 2, 3, 4], "time": pd.to_datetime(["2025-11-01 10:00"] * 4 + ["2025-11-02 10:00"])})
    table = count_airport_days(found, flights)
    assert table.loc["2025-11-01"].tolist() == [2, 0, 0, 0, 0, 0]
    assert table.loc["2025-11-02"].tolist() == [0, 1, 0, 0, 0, 0]


def test_a_day_without_alarms_is_there_too():
    flights = pd.DataFrame({"flight": [1], "icao": ["a"], "airport": ["Delhi"], "day": ["2025-11-06"]})
    table = count_airport_days(pd.DataFrame({"flight": [], "time": []}), flights)
    assert table.loc["2025-11-06"].tolist() == [0] * 6


def test_wrong_days():
    # Delhi on 2 November has to be marked and has 3 planes. On 3 November 2 planes are too few.
    # Mumbai on 2 November and Delhi on 6 November may not be marked, and 2 planes don't mark an airport
    counts = pd.DataFrame({"Delhi": [3, 2, 4], "Mumbai": [3, 2, 0]}, index=["2025-11-02", "2025-11-03", "2025-11-06"])
    assert wrong_days(counts) == [("2025-11-02", "Mumbai"), ("2025-11-03", "Delhi"), ("2025-11-06", "Delhi")]


def test_days_unlike_the_judge():
    # Delhi on 1 March: 3 planes went wrong and 3 were caught, so both agree. Mumbai: 3 went wrong, only 2 were caught.
    # On 2 March 2 planes went wrong at Delhi, which is no real event, so its mark is wrong
    counts = pd.DataFrame({"Delhi": [3, 4], "Mumbai": [2, 0]}, index=["2026-03-01", "2026-03-02"])
    events = pd.DataFrame({"Delhi": [3, 2], "Mumbai": [3, 0]}, index=["2026-03-01", "2026-03-02"])
    assert days_unlike_the_judge(counts, events) == [("2026-03-01", "Mumbai"), ("2026-03-02", "Delhi")]
    # without a real event no airport day may be marked
    assert days_unlike_the_judge(counts, events * 0) == [("2026-03-01", "Delhi"), ("2026-03-02", "Delhi")]
