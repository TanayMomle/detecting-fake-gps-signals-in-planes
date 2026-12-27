import pandas as pd

from jump_results import india, jump_table, near_delhi


def test_indian_time():
    assert india(pd.Timestamp("2025-11-03 20:00:00")) == "2025-11-04 01:30:00"


def test_needed_speed():
    # 20 km in 50 seconds are 20 / 50 x 3600 = 1440 km/h
    time = pd.Series([pd.Timestamp("2025-11-03 20:00:00")])
    row = jump_table(pd.DataFrame({"time_1": time, "time_2": time, "km": 20.04, "seconds": 50.1})).iloc[0]
    assert (row.km, row.needed_kmh, row.time_1_india) == (20.0, 1440, "2025-11-04 01:30:00")


def test_near_delhi():
    # 1.348 degrees north of Delhi airport is 149.9 km away, 1.350 degrees is 150.1 km
    places = pd.DataFrame({"lat": [28.5665 + 1.348, 28.5665 + 1.350], "lon": 77.1031})
    assert near_delhi(places).index.tolist() == [0]
