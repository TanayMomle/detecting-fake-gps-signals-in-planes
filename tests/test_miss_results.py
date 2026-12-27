import pandas as pd

from miss_results import between


def test_between_uses_indian_time():
    # 03:20:00 UTC is 08:50:00 in India, 03:22:00 is 08:52:00 and that is outside
    misses = pd.DataFrame({"time": pd.to_datetime(["2025-10-29 03:19:59", "2025-10-29 03:20:00", "2025-10-29 03:21:59", "2025-10-29 03:22:00"])})
    assert between(misses, "2025-10-29 08:50", "2025-10-29 08:52").index.tolist() == [1, 2]
