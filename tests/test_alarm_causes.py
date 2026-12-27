import pandas as pd
import pytest

from alarm_causes import add_causes, alarm_list, count_causes

T = pd.Timestamp("2025-11-06 10:00:00")


def example():
    flights = pd.DataFrame({"flight": [1, 1, 2, 3], "day": "2025-11-06", "icao": ["b", "b", "a", "c"], "airport": "Delhi",
                            "height_ft": 5000, "gps_height_ft": [5200, 4900, None, 5000]})
    minute = pd.Timedelta(minutes=1)
    drift = pd.DataFrame({"flight": [1, 1], "time": [T + 2 * minute, T + 3 * minute]})
    miss = pd.DataFrame({"flight": [1, 2], "time": [T + minute, T]})
    return flights, {"miss_check": miss, "drift_check": drift, "together": pd.concat([miss, drift])}


def test_alarm_list():
    # flight 1 has alarms from two checks, the first at 10:01 UTC, which is 15:31 in India. Its GPS height is 100 ft lower once
    table = alarm_list(*example()).set_index("icao")
    assert table.index.tolist() == ["a", "b"]
    assert table.loc["b"].tolist() == ["2025-11-06", "Delhi", "miss_check and drift_check", "15:31:00", -100]
    assert table.loc["a", "checks"] == "miss_check" and pd.isna(table.loc["a", "lowest_difference_ft"])


def causes(*names):
    return pd.DataFrame({"day": "2025-11-06", "icao": ["a", "b"][:len(names)], "cause": names, "what_the_lines_show": "x"})


def test_every_alarm_needs_a_cause():
    alarms = alarm_list(*example())
    assert add_causes(alarms, causes("unknown", "late time stamp")).cause.tolist() == ["unknown", "late time stamp"]
    with pytest.raises(SystemExit, match="2025-11-06 b"):
        add_causes(alarms, causes("unknown"))
    with pytest.raises(SystemExit, match="2025-11-06 a"):
        add_causes(alarms, causes("ghost", "unknown"))


def test_count_causes():
    table = count_causes(pd.DataFrame({"cause": ["unknown", "late time stamp", "unknown"]})).set_index("cause").alarms
    assert table.to_dict() == {"late time stamp": 1, "one broken report": 0, "wrong speed or direction": 0, "real odd flying": 0, "unknown": 2}
