import pandas as pd

from wrong_alarms import count_alarms, count_each_check


def test_a_flight_counts_once():
    # the first day has 3 alarms in 2 flights: 2 of 4,000 flights are 0.5 in 1,000. Together 3 of 5,000 are 0.6
    table = count_alarms({"2025-11-06": (4000, pd.DataFrame({"flight": [7, 7, 9]})), "2025-11-07": (1000, pd.DataFrame({"flight": [7]}))})
    assert table.to_numpy().tolist() == [["2025-11-06", 4000, 2, 0.5], ["2025-11-07", 1000, 1, 1.0], ["all", 5000, 3, 0.6]]


def test_count_each_check():
    # 800 flights, 500 on the first day. One check has alarms in flight 3 (two of them) and in flight 600
    flights = pd.DataFrame({"flight": range(800), "day": ["2025-10-29"] * 500 + ["2025-11-06"] * 300})
    table = count_each_check(flights, {"one": pd.DataFrame({"flight": [3, 3, 600]}), "none": pd.DataFrame({"flight": []})})
    assert table.columns.tolist() == ["check", "2025-10-29", "2025-11-06", "all_days", "per_1000"]
    # 2 of 800 flights are 2.5 in 1,000
    assert table.values.tolist() == [["one", 1, 1, 2, 2.5], ["none", 0, 0, 0, 0.0]]
