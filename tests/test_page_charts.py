import pandas as pd

from page_charts import jumps_by_day


def test_jumps_by_day_takes_the_highest_other_airport():
    days = pd.DataFrame({"day": ["2025-10-31", "2025-11-01"], "Delhi": [15, 18], "Mumbai": [0, 1], "Bengaluru": [2, 0], "Hyderabad": [1, 0],
                         "Kolkata": [0, 0], "Chennai": [0, 0], "all": [18, 19]})
    delhi, others = jumps_by_day(days).data
    assert list(delhi.x) == ["31<br>Oct", "1<br>Nov"]
    assert (list(delhi.y), list(others.y)) == ([15, 18], [2, 1])
