import pandas as pd

from fake_results import join_days


def test_join_days():
    # flight 1 of both days are two different flights
    days = {"2025-10-29": pd.DataFrame({"flight": [1, 1, 3]}), "2025-11-06": pd.DataFrame({"flight": [1, 2]})}
    flights = join_days(days)
    assert flights.flight.tolist() == [0, 0, 1, 2, 3]
    assert flights.day.tolist() == ["2025-10-29"] * 3 + ["2025-11-06"] * 2
