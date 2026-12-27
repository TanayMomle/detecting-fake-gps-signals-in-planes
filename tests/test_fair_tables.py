import numpy as np
import pandas as pd

from fair_tables import coverage, normal_flights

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
    # 10, 12 and 15 o'clock have reports, so 21 hours are empty everywhere
    assert table.loc[("2026-01-05", "all")].tolist() == [2, 125, 3, 21]


def test_normal_flights():
    # Delhi is marked on the first day only, and 2 planes at Mumbai are too few for a mark
    flights = pd.DataFrame({"flight": [1, 1, 2, 3, 4], "day": ["d1", "d1", "d1", "d2", "d2"],
                            "airport": ["Delhi", "Delhi", "Mumbai", "Delhi", "Mumbai"]})
    counts = pd.DataFrame({"Delhi": [3, 0], "Mumbai": [2, 0]}, index=["d1", "d2"])
    assert normal_flights(flights, counts).flight.tolist() == [2, 3, 4]
    assert len(normal_flights(flights, counts * 0)) == 5
