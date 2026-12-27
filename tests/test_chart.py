import pandas as pd

from chart import draw


def test_each_line_shows_the_numbers_of_its_check():
    made = pd.DataFrame({
        "kind": ["jump", "jump", "drift", "drift"], "size_km": [5, 20, 5, 20],
        "jump_rule": [0, 87, 0, 35], "miss_check": [94, 98, 78, 89], "drift_check": [3, 97, 1, 96]})
    jumps, drifts = draw(made).axes
    assert (jumps.get_title(loc="left"), drifts.get_title(loc="left")) == ("Jumps", "Drifts")
    assert {line.get_label(): list(line.get_ydata()) for line in jumps.lines} == {
        "rule for big jumps": [0, 87], "miss check": [94, 98], "drift check": [3, 97]}
    assert {line.get_label(): list(line.get_ydata()) for line in drifts.lines} == {
        "rule for big jumps": [0, 35], "miss check": [78, 89], "drift check": [1, 96]}
    assert list(drifts.lines[0].get_xdata()) == [5, 20]
