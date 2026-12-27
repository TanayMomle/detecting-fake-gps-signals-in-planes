import pandas as pd

from clock_error import by_minute, is_clock_error, reports_by_second


def test_minutes_in_indian_time():
    # 03:20 UTC is 08:50 in India. The first two misses are from one flight, the last one is a minute later
    misses = pd.DataFrame({
        "time": pd.to_datetime(["2025-10-29 03:20:00", "2025-10-29 03:20:59", "2025-10-29 03:20:30", "2025-10-29 03:21:00"]),
        "flight": [1, 1, 2, 2], "airport": ["Delhi", "Delhi", "Mumbai", "Mumbai"], "km": 1.5})
    assert by_minute(misses).to_numpy().tolist() == [["2025-10-29 08:50", 3, 2, 2], ["2025-10-29 08:51", 1, 1, 1]]


def test_reports_by_second():
    # 03:20:01 UTC is 08:50:01 in India. Nothing comes in at 08:50:02, the last report is one second too late
    reports = pd.DataFrame({
        "time": pd.to_datetime(["2025-10-29 03:20:01.000", "2025-10-29 03:20:01.990", "2025-10-29 03:20:03.500", "2025-10-29 03:20:04.000"]),
        "lat": [28.5, 19.0, 28.5, 28.5], "lon": [77.1, 72.9, 77.1, 77.1]})
    table = reports_by_second(reports, "2025-10-29 08:50:01", "2025-10-29 08:50:03")
    assert table.Delhi.tolist() == [1, 0, 1]
    assert table.Mumbai.tolist() == [1, 0, 0]
    assert table.Chennai.tolist() == [0, 0, 0]


def test_clock_error():
    # after a gap of 10 seconds 0.35 + 0.02 x 10 = 0.55 km to the side are allowed
    misses = pd.DataFrame({
        "seconds": 10, "along_seconds": [-30, 30.1, -30.1, 5, 5], "across_km": [0.1, 0.1, 0.1, 0.549, 0.551]})
    assert is_clock_error(misses).tolist() == [True, False, False, True, False]
