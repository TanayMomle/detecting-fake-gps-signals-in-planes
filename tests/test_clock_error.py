import pandas as pd

from clock_error import by_minute


def test_minutes_in_indian_time():
    # 03:20 UTC is 08:50 in India. The first two misses are from one flight, the last one is a minute later
    misses = pd.DataFrame({
        "time": pd.to_datetime(["2025-10-29 03:20:00", "2025-10-29 03:20:59", "2025-10-29 03:20:30", "2025-10-29 03:21:00"]),
        "flight": [1, 1, 2, 2], "airport": ["Delhi", "Delhi", "Mumbai", "Mumbai"], "km": 1.5})
    assert by_minute(misses).to_numpy().tolist() == [["2025-10-29 08:50", 3, 2, 2], ["2025-10-29 08:51", 1, 1, 1]]
