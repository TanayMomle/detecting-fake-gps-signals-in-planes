import pandas as pd

from gps_height_results import count_dates, hour_to_replay


def test_count_dates():
    # 18:30 UTC is midnight in India. Plane a flies on 6 November at 18:29 UTC, so still on the 6th in India,
    # plane b at 18:30, which is the 7th, and plane c on 7 November at 18:30 UTC, which is the 8th. Only b has a wrong height
    reports = pd.DataFrame({"icao": ["a", "b", "c"], "height_ft": 9000, "gps_height_ft": [9000, 5850, 9000],
                            "time": pd.to_datetime(["2025-11-06 18:29", "2025-11-06 18:30", "2025-11-07 18:30"])})
    table = count_dates(reports, reports[reports.icao == "a"], ["2025-11-06", "2025-11-07"]).set_index("date_in_india")
    assert table.loc["2025-11-06"].tolist() == [1, 1, 0]
    assert table.loc["2025-11-07"].tolist() == [1, 0, 1]


def test_hour_to_replay():
    alarms = pd.DataFrame({"icao": ["a", "b", "c"], "time": pd.to_datetime(["2025-11-02 11:29:38", "2025-11-02 12:00:00", "2025-11-02 20:00:00"])})
    hour = hour_to_replay(alarms).iloc[0]
    assert hour.planes_caught == 2
    assert [str(hour[side]) for side in ("start_utc", "end_utc", "start_india", "end_india")] == [
        "2025-11-02 11:29:38", "2025-11-02 12:29:38", "2025-11-02 16:59:38", "2025-11-02 17:59:38"]
