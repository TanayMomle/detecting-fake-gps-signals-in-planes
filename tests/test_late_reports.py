import numpy as np
import pandas as pd

from late_reports import on_its_path, path_table, stood_still, stood_still_before


def flights(*rows):
    """flight, time, latitude, speed in knots. All fly north. 0.01 degree of latitude is 1.11 km"""
    table = pd.DataFrame(rows, columns=["flight", "time", "lat", "speed_kt"])
    return table.assign(time=pd.to_datetime("2026-11-18 " + table.time, format="ISO8601"), lon=78.0)


def test_on_its_path():
    # after 50 seconds 0.35 + 0.02 x 50 = 1.35 km to the side are allowed, however late the report is
    misses = pd.DataFrame({"seconds": 50, "along_seconds": [120, 120], "across_km": [1.34, 1.36]})
    assert on_its_path(misses).tolist() == [True, False]


def test_path_table():
    # after 10 seconds the limit is 1.14 x (0.3 + 0.09 x 10) = 1.37 km. 0.55 km to the side are allowed
    misses = pd.DataFrame({
        "flight": [1, 1, 1, 2, 2, 3], "seconds": 10, "km": [1.3, 11, 12, 11, 9, 1.3],
        "along_seconds": [5, -50, 47, 40, 1, 5], "across_km": [0.9, 0.1, 0.2, 0.1, 8.9, 0.9]})
    table = path_table(misses, [1, 2, 3])
    # the first miss of flight 1 is under the limit, so its 0.9 km don't count. Flight 3 has nothing over the limit
    assert table.loc[1].tolist() == [50, 0.2, True]
    assert table.loc[2].tolist() == [40, 8.9, False]
    assert table.loc[3].isna().all()


def test_stood_still():
    # 486 knots are 900 km/h, so 0.25 km in a second. In 40 seconds the plane needs 10 km
    table = flights((1, "10:00:00", 17.00, 486), (1, "10:00:40", 17.04, 486), (1, "10:01:20", 17.09, 486),
                    # 4 seconds need 1 km, and without any movement that is 1 km too short
                    (1, "10:01:24.100", 17.09, 486), (1, "10:01:27.900", 17.09, 486),
                    # another flight at the same place
                    (2, "10:02:40", 17.09, 486), (2, "10:03:20", 17.13, np.nan), (2, "10:04:00", 17.17, 486))
    # 0.04 degree is 4.4 km, less than 5. 0.05 degree is 5.6 km. Where one of two speeds is missing, the other one counts
    assert stood_still(table).tolist() == [False, True, False, True, False, False, True, True]


def test_stood_still_before():
    # both flights stand still at 10:00:40. Flight 1 has an alarm 2 minutes later, flight 2 one second after that
    table = flights((1, "10:00:00", 17.0, 486), (1, "10:00:40", 17.0, 486), (2, "10:00:00", 17.0, 486), (2, "10:00:40", 17.0, 486))
    alarms = pd.DataFrame({"flight": [1, 1, 2, 2], "time": pd.to_datetime([
        "2026-11-18 10:00:40", "2026-11-18 10:02:40", "2026-11-18 10:00:50", "2026-11-18 10:02:41"])})
    assert stood_still_before(table, alarms).to_dict() == {1: True, 2: False}
