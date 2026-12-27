import pandas as pd

from day_chart import draw_days


def test_draw_days():
    counts = pd.DataFrame({"day": ["2025-10-29", "2025-10-30", "2025-10-31"], "caught": [0, 17, 12], "wrong_height": [0, 11, 22]})
    axis = draw_days(counts, ["2025-10-30", "2025-10-31"]).axes[0]
    # the grey field covers the two Delhi days, from the middle between bars 0 and 1 to the end of bar 2
    field = axis.patches[0]
    assert [field.get_x(), field.get_x() + field.get_width()] == [0.5, 2.5]
    # one group of bars for each number, three days each, and every bar has its number written on it
    assert [[bar.get_height() for bar in group] for group in axis.containers] == [[0, 17, 12], [0, 11, 22]]
    assert [label.get_text() for label in axis.get_xticklabels()] == ["29 Oct", "30 Oct", "31 Oct"]
    assert {"17", "12", "11", "22"} <= {text.get_text() for text in axis.texts}
