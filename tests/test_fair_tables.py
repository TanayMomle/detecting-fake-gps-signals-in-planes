import numpy as np
import pandas as pd

from fair_tables import compare_results, count_too_low, count_wrong_alarms, coverage, normal_flights, planes_too_low
from practice_marks import add_mark_4, compare_with_marks

DELHI, MUMBAI = (28.6, 77.1), (19.1, 72.9)


def plane(icao, start, place, reports=40):
    # stands still and sends a report every 10 seconds. 40 reports are 6 minutes and 30 seconds, so one flight
    return pd.DataFrame({"icao": icao, "time": pd.Timestamp(start) + pd.to_timedelta(np.arange(reports) * 10, unit="s"),
                         "lat": place[0], "lon": place[1]})


def test_coverage():
    # Delhi has plane a at 10 and at 12 o'clock and plane b with 5 reports at 10, which are no flight. Mumbai has plane a at 15 o'clock
    day = pd.concat([plane("a", "2026-01-05 10:00", DELHI), plane("a", "2026-01-05 12:00", DELHI), plane("a", "2026-01-05 15:00", MUMBAI),
                     plane("b", "2026-01-05 10:00", DELHI, 5)], ignore_index=True)
    table = coverage({"2026-01-05": day}).set_index(["day", "airport"])
    assert list(table.columns) == ["planes", "reports", "flights", "hours_without_data"]
    assert table.loc[("2026-01-05", "Delhi")].tolist() == [2, 85, 2, 22]
    assert table.loc[("2026-01-05", "Mumbai")].tolist() == [1, 40, 1, 23]
    assert table.loc[("2026-01-05", "Chennai")].tolist() == [0, 0, 0, 24]
    # a plane with a report every hour leaves no hour without data
    hourly = plane("c", "2026-01-06 00:30", DELHI, 24).assign(time=pd.Timestamp("2026-01-06 00:30") + pd.to_timedelta(np.arange(24), unit="h"))
    assert coverage({"2026-01-06": hourly}).set_index("airport").hours_without_data[["Delhi", "all", "Mumbai"]].tolist() == [0, 0, 24]
    # 10, 12 and 15 o'clock have reports, so 21 hours are empty everywhere
    assert table.loc[("2026-01-05", "all")].tolist() == [2, 125, 3, 21]


def test_normal_flights():
    # Delhi is marked on the first day only, and 2 planes at Mumbai are too few for a mark
    flights = pd.DataFrame({"flight": [1, 1, 2, 3, 4], "day": ["d1", "d1", "d1", "d2", "d2"],
                            "airport": ["Delhi", "Delhi", "Mumbai", "Delhi", "Mumbai"]})
    counts = pd.DataFrame({"Delhi": [3, 0], "Mumbai": [2, 0]}, index=["d1", "d2"])
    assert normal_flights(flights, counts).flight.tolist() == [2, 3, 4]
    assert len(normal_flights(flights, counts * 0)) == 5


def test_planes_too_low():
    # plane a is 3,000 ft too low in two reports and b only 2,975 ft. On the next day only b is too low
    first = pd.DataFrame({"icao": ["a", "a", "b"], "height_ft": 5000, "gps_height_ft": [2000, 2000, 2025]})
    second = pd.DataFrame({"icao": ["a", "b"], "height_ft": 5000, "gps_height_ft": [5000, 1850]})
    assert planes_too_low({"d1": first, "d2": second}).tolist() == [("d1", "a"), ("d2", "b")]


def test_count_too_low():
    # d1 has 4 planes with a wrong height: the old way catches a, the new way a, b and c. Plane x is caught but its height was fine.
    # On d2 plane a is wrong again and nobody catches it there, d3 has no wrong height
    too_low = pd.MultiIndex.from_tuples([("d1", "a"), ("d1", "b"), ("d1", "c"), ("d1", "e"), ("d2", "a")], names=["day", "icao"])
    caught = {"old_way": pd.MultiIndex.from_tuples([("d1", "a"), ("d2", "x")]), "new_way": pd.MultiIndex.from_tuples([("d1", "a"), ("d1", "b"), ("d1", "c")])}
    table = count_too_low(too_low, ["d1", "d2", "d3"], caught).set_index("day")
    assert list(table.columns) == ["planes", "old_way", "new_way", "old_way_of_100", "new_way_of_100"]
    assert table.loc["d1"].tolist() == [4, 1, 3, 25, 75]
    assert table.loc["d2"].tolist() == [1, 0, 0, 0, 0]
    assert table.loc["d3"].tolist()[:3] == [0, 0, 0] and pd.isna(table.loc["d3", "old_way_of_100"])
    assert table.loc["all"].tolist() == [5, 1, 3, 20, 60]


def test_no_wrong_height_at_all():
    fine = pd.DataFrame({"icao": ["a"], "height_ft": 5000, "gps_height_ft": 5000})
    too_low = planes_too_low({"d1": fine, "d2": fine})
    table = count_too_low(too_low, ["d1", "d2"], {"old_way": pd.MultiIndex.from_tuples([("d1", "a")])}).set_index("day")
    assert table.planes.tolist() == [0, 0, 0] and table.old_way.tolist() == [0, 0, 0]


def test_count_wrong_alarms():
    # flights 1 and 2 are plane a on the first day, flight 3 is plane a on the second day, flight 4 is plane b
    flights = pd.DataFrame({"flight": [1, 1, 2, 3, 4], "day": ["d1", "d1", "d1", "d2", "d2"], "icao": ["a", "a", "a", "a", "b"]})
    found = {"old_way": pd.DataFrame({"flight": [1, 1, 2, 3]}), "new_way": pd.DataFrame({"flight": [4]})}
    too_low = pd.MultiIndex.from_tuples([("d1", "a"), ("d1", "b")], names=["day", "icao"])
    table = count_wrong_alarms({"some": flights[flights.day == "d2"], "all": flights}, found, too_low).set_index(["flights_of", "check"])
    # on the second day 1 of 2 flights has an alarm for each way, so 500 in 1,000. No plane had a wrong height on that day
    assert table.loc[("some", "old_way")].tolist() == [2, 1, 500, 1, 0]
    assert table.loc[("some", "new_way")].tolist() == [2, 1, 500, 1, 0]
    # on both days 3 of 4 flights. They belong to plane a on two days, and its height was wrong on the first one
    assert table.loc[("all", "old_way")].tolist() == [4, 3, 750, 2, 1]


def marks(jumps, drifts, wrong, airport_days, wrong_days):
    made = pd.DataFrame({"kind": ["jump", "drift"], "size_km": [5, 20], "together": [jumps, drifts]})
    return add_mark_4(compare_with_marks(made, made, wrong), airport_days, wrong_days)


def test_compare_results():
    # old way in the fair test: 89.93 of 100 is under 90, 95 is enough, 2.004 wrong alarms are over 2, and 60 of 60 airport days are right
    table = compare_results({"old_way": marks(94, 98, 0.86, 78, 0), "new_way": marks(95, 99, 1.29, 78, 1)},
                            {"old_way": marks(89.93, 95, 2.004, 60, 0), "new_way": marks(90, 85, 2, 60, 2)})
    assert table.needed.tolist() == ["at least 90", "at least 90", "at most 2", "all"]
    assert table.old_way_practice.tolist() == ["94.00", "98.00", "0.86", "78 of 78"]
    assert table.old_way_fair.tolist() == ["89.93", "95.00", "2.00", "60 of 60"]
    assert table.old_way_state.tolist() == ["failed", "passed", "failed", "passed"]
    assert table.new_way_practice.tolist() == ["95.00", "99.00", "1.29", "77 of 78"]
    assert table.new_way_fair.tolist() == ["90.00", "85.00", "2.00", "58 of 60"]
    assert table.new_way_state.tolist() == ["passed", "failed", "passed", "failed"]
