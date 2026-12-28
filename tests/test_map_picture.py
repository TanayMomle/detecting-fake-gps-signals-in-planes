import pandas as pd

from map_picture import one_moment
from page_map import moving_map

TOWNS = pd.read_csv("towns.csv")


def test_one_moment():
    # the second picture has one plane at 11 km and a wrong one at 54 km that came from -20 km
    table = pd.DataFrame({
        "picture": [0, 1, 1], "time_india": ["16:59:38", "16:59:48", "16:59:48"], "km_east": [10.0, 11.0, 54.0], "km_north": [5.0, 5.0, 56.0],
        "wrong": [False, False, True], "good_km_east": [None, None, -20.0], "good_km_north": [None, None, -30.0]})
    chart = one_moment(table, TOWNS, "16:59:48")
    assert [layer.x for layer in chart.data[-3:]] == [(11.0,), (-20.0, 54.0, None), (54.0,)]
    assert [layer.y for layer in chart.data[-3:]] == [(5.0,), (-30.0, 56.0, None), (56.0,)]
    # the first picture has no wrong plane, and the rest of the map is the same in both
    first = one_moment(table, TOWNS, "16:59:38")
    assert [layer.x for layer in first.data[-3:]] == [(10.0,), (None,), (None,)]
    assert chart.data[:-3] == first.data[:-3] == moving_map(table, TOWNS).data[:-3]
    assert (len(chart.frames), len(chart.layout.updatemenus), len(chart.layout.sliders)) == (0, 0, 0)
