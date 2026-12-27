import pandas as pd

from keep_rule import decide
from practice_marks import STATE


def marks(*reached):
    return pd.DataFrame({"mark": [f"{number}. a mark" for number in range(1, 5)], "state": [STATE[r] for r in reached]})


def made(old_1, new_1, old_2, new_2):
    # the drift of 1 km gets much better, but only jumps count for the rule
    return pd.DataFrame({"kind": ["drift", "jump", "jump"], "size_km": [1, 1, 2], "old_way": [0, old_1, old_2], "new_way": [90, new_1, new_2]})


def test_everything_just_enough():
    # 13 and 163 of 1,500 jumps are 10 of 100 apart, 66 and 76 of 100 as well, and 5 lost planes are allowed
    table = decide(marks(True, True, True, True), made(13 / 1500 * 100, 163 / 1500 * 100, 66, 76), 5)
    assert table.state.tolist() == ["yes"] * 5
    assert table.result.tolist() == [4, 10, 10, 5, "the new way replaces the old one"]


def test_one_miss_is_enough_to_keep_the_old_way():
    good = marks(True, True, True, True), made(30, 45, 60, 75), 0
    for bad in [(marks(True, True, True, False), *good[1:]), (good[0], made(30, 39.9, 60, 75), 0),
                (good[0], made(30, 45, 60, 69.9), 0), (*good[:2], 6)]:
        table = decide(*bad)
        assert table.state.tolist().count("no") == 2
        assert table.result.iloc[-1] == "the old way stays"
