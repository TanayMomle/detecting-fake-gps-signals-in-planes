import pandas as pd

from practice_marks import add_mark_4, compare_with_marks


def made(*together):
    return pd.DataFrame({"kind": ["jump"] * 3 + ["drift"] * 3, "size_km": [3, 5, 8, 12, 20, 40], "together": together})


def test_the_worst_size_decides():
    # jumps of 3 km and drifts of 12 km don't count for the marks
    table = compare_with_marks(made(50, 90, 99, 40, 89.9, 100), made(1, 60, 50, 1, 70, 80), 2)
    assert table.result.tolist() == [90, 89.9, 2]
    assert table.without_the_way_back.tolist()[:2] == [50, 70]
    # exactly 90 and exactly 2 are enough
    assert table.state.tolist() == ["reached on the practice days", "not reached", "reached on the practice days"]


def test_too_many_wrong_alarms():
    assert compare_with_marks(made(*[95] * 6), made(*[95] * 6), 2.01).state.tolist()[2] == "not reached"


def test_mark_4():
    # 13 days at 6 airports are 78 airport days. One wrong day is enough to miss the mark
    table = compare_with_marks(made(*[95] * 6), made(*[95] * 6), 1)
    assert add_mark_4(table, 78, 0).iloc[3].tolist()[2:] == [78, None, "reached on the practice days"]
    assert add_mark_4(table, 78, 1).iloc[3].tolist()[2:] == [77, None, "not reached"]
