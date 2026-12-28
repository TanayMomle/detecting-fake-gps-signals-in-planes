import json

import pandas as pd
import pytest

from page_look import WRONG
from page_map import moving_map, one_picture, still_map

TOWNS = pd.read_csv("towns.csv")


def table():
    """picture 0 has one plane that makes sense, picture 1 has it again and one wrong plane"""
    return pd.DataFrame({
        "picture": [0, 1, 1], "time_india": ["16:59:38", "16:59:48", "16:59:48"], "km_east": [10.0, 11.0, 54.0], "km_north": [5.0, 5.0, 56.0],
        "wrong": [False, False, True], "good_km_east": [None, None, -20.0], "good_km_north": [None, None, -30.0]})


@pytest.fixture(scope="module")
def hour():
    return moving_map(pd.read_csv("results/map_pictures.csv"), TOWNS).to_plotly_json()


def test_a_picture_has_three_layers():
    good, line, wrong = one_picture(table()[1:])
    assert (good.x, good.y) == ((11.0,), (5.0,))
    assert (wrong.x, wrong.y) == ((54.0,), (56.0,))
    # the line runs from the last place that made sense to the wrong one
    assert (line.x, line.y) == ((-20.0, 54.0, None), (-30.0, 56.0, None))


def test_the_legend_shows_all_three_layers_before_anything_is_wrong():
    layers = [trace for trace in moving_map(table(), TOWNS).data if trace.showlegend is None]
    assert [trace.name for trace in layers] == ["position makes sense", "from the last position that made sense", "wrong position"]
    # Plotly leaves a layer out of the legend when its list of places is empty
    assert [len(trace.x) for trace in layers] == [1, 1, 1]
    assert layers[2].x == (None,)


def test_the_hour_plays_in_36_seconds(hour):
    play, pause = hour["layout"]["updatemenus"][0]["buttons"]
    # 361 pictures x 0.1 seconds = 36.1 seconds
    assert len(hour["frames"]) == 361
    assert play["args"][1]["frame"] == {"duration": 100, "redraw": False}
    assert (play["label"], pause["label"], pause["args"][0]) == ("Play", "Pause", [None])


def test_the_slider_stops_every_30_seconds(hour):
    slider = hour["layout"]["sliders"][0]
    # 3,600 / 30 = 120 steps after the first one
    assert len(slider["steps"]) == 121
    assert [step["label"] for step in slider["steps"][:3]] == ["16:59:38", "17:00:08", "17:00:38"]
    assert slider["steps"][1]["args"][0] == ["3"]
    assert (slider["ticklen"], slider["minorticklen"]) == (0, 0)
    # Plotly's usual 10 leaves 5 pixels between the knob and the buttons, so 16 more make it 21
    assert slider["currentvalue"]["offset"] == 26


def test_both_directions_have_the_same_scale(hour):
    assert hour["layout"]["yaxis"]["scaleanchor"] == "x"
    assert [ring["x1"] for ring in hour["layout"]["shapes"]] == [50, 100, 150]


def test_magenta_is_only_for_wrong_positions(hour):
    marked = [trace["name"] for trace in hour["data"] if WRONG in json.dumps(trace)]
    assert marked == ["wrong position"]
    assert WRONG not in json.dumps(hour["layout"])


def test_the_still_map_shows_every_wrong_position():
    positions = pd.read_csv("results/map_wrong_positions.csv")
    chart = still_map(positions, TOWNS, pd.read_csv("results/crowded_places.csv").head(2), [12, 7])
    wrong = chart.data[-1]
    assert (list(wrong.x), list(wrong.y)) == (positions.km_east.tolist(), positions.km_north.tolist())
    assert wrong.marker.color == WRONG
    # the crowded place at 29.0678, 77.6579 is 54.1 km east and 55.7 km north of Delhi airport:
    # 0.5548 degrees x 111.195 x cosine of 28.817 degrees (0.87616) = 54.05, and 0.5013 degrees x 111.195 = 55.74
    assert [(note.text, note.x, note.y) for note in chart.layout.annotations][0] == ("12 planes", 54.1, 55.7)
    assert chart.layout.annotations[1].text == "7 planes"
