import pandas as pd
import pytest

from normal_miss import by_gap


def test_groups_and_middle_value():
    # exactly 5 seconds belongs to the first group, 5.1 to the second
    table = by_gap(pd.DataFrame({"seconds": [1, 5, 4, 5.1, 900], "km": [0.1, 0.3, 0.2, 7.0, 9.0]})).set_index("gap_seconds")
    assert table.pairs.tolist() == [3, 1, 0, 0, 0, 1]
    assert table.middle_km["0-5"] == 0.2
    assert table.middle_km["5-15"] == 7
    assert table.middle_km["180-900"] == 9


def test_999_of_1000():
    # the misses are 0, 1, 2 up to 1000 km. 999 of 1,000 is place 999 on the way from 0 to 1000
    table = by_gap(pd.DataFrame({"seconds": 1, "km": range(1001)}))
    assert table.km_999_of_1000[0] == pytest.approx(999)


def test_middle_value_is_not_the_mean():
    # one big miss doesn't move the middle value. The mean would be 0.4
    assert by_gap(pd.DataFrame({"seconds": 1, "km": [0.1, 0.2, 0.9]})).middle_km[0] == 0.2
