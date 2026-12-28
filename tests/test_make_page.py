import json
import re

import pytest
from plotly.offline import get_plotlyjs_version

from make_page import PAGE, page
from page_look import WRONG
from page_numbers import read


@pytest.fixture(scope="module")
def finished():
    return page()


def numbers_in(finished, name):
    """what Plotly draws in the chart with this name, as it stands in the finished page"""
    start = finished.index("[", finished.index("Plotly.newPlot(", finished.index(f'id="{name}"')))
    return json.JSONDecoder().raw_decode(finished[start:])[0]


def test_the_saved_page_is_up_to_date(finished):
    # when this fails, a table or the code has changed after the page was made: run python src/make_page.py
    assert PAGE.read_text(encoding="utf-8") == finished


def test_there_is_no_plane_id_in_the_page(finished):
    # a plane id is six signs from 0-9 and a-f. Colours look the same but have a # in front, and links have long numbers
    without_links = re.sub(r'href="[^"]*"', "", finished.lower())
    assert re.findall(r"(?<![#\w.])[0-9a-f]{6}(?![\w.])", without_links) == []
    ids = set(read("jumps").icao) | set(read("missed_planes").icao)
    assert len(ids) > 160
    assert [icao for icao in ids if str(icao) in without_links] == []


def test_the_charts_show_the_numbers_of_the_result_files(finished):
    days, fakes, seconds = read("jump_days"), read("made_fakes"), read("after_the_test/one_late_batch")
    opinions = read("two_opinions").query("airport == 'Delhi'")
    assert numbers_in(finished, "jumps")[0]["y"] == days.Delhi.tolist()
    assert [line["y"] for line in numbers_in(finished, "sizes")] == [fakes[fakes.kind == kind].together.tolist() for kind in ("jump", "drift")]
    assert [bars["y"] for bars in numbers_in(finished, "opinion")] == [opinions.caught.tolist(), opinions.wrong_height.tolist()]
    assert numbers_in(finished, "late")[0]["y"] == seconds.Hyderabad.tolist()
    assert numbers_in(finished, "still")[-1]["x"] == read("map_wrong_positions").km_east.tolist()


def test_the_page_uses_the_plotly_script_of_the_python_package(finished):
    assert re.findall(r'<script src="([^"]*)"', finished) == [f"https://cdn.plot.ly/plotly-basic-{get_plotlyjs_version()}.min.js"]


def test_only_the_two_maps_use_magenta(finished):
    charts = "moving", "still", "jumps", "sizes", "opinion", "late"
    assert [name for name in charts if WRONG in json.dumps(numbers_in(finished, name))] == ["moving", "still"]
    # one layer in each map, so it stands nowhere else in the page
    assert finished.count(WRONG) == 2


def test_the_page_is_under_1_mb_and_does_not_start_to_play(finished):
    assert len(finished.encode()) < 1_000_000
    # with auto_play Plotly would write a call of animate without a button
    assert "Plotly.animate(" not in finished
