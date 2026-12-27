import pandas as pd

from page_charts import fake_sizes, jumps_by_day, late_batch, second_opinion


def test_jumps_by_day_takes_the_highest_other_airport():
    days = pd.DataFrame({"day": ["2025-10-31", "2025-11-01", "2025-11-02"], "Delhi": [15, 18, 52], "Mumbai": [0, 1, 0], "Bengaluru": [2, 0, 0], "Hyderabad": [1, 0, 0],
                         "Kolkata": 0, "Chennai": 0, "all": [18, 19, 52]})
    delhi, others = jumps_by_day(days).data
    assert list(delhi.x) == ["31<br>Oct", "1<br>Nov", "2"]
    assert (list(delhi.y), list(others.y)) == ([15, 18, 52], [2, 1, 0])


def test_fake_sizes_shows_all_checks_together():
    fakes = pd.DataFrame({"kind": ["jump", "jump", "drift"], "size_km": [1, 5, 1], "jump_rule": [0, 0, 0], "together": [32.0, 93.9, 15.7]})
    jumps, drifts = fake_sizes(fakes).data
    assert (list(jumps.x), list(jumps.y)) == ([1, 5], [32.0, 93.9])
    assert (list(drifts.x), list(drifts.y)) == ([1], [15.7])


def test_second_opinion_shows_only_delhi():
    opinions = pd.DataFrame({"day": ["2025-11-02"] * 2, "airport": ["Delhi", "Mumbai"], "planes": [500, 400], "caught": [71, 3], "wrong_height": [80, 1]})
    caught, wrong_height = second_opinion(opinions).data
    assert (list(caught.y), list(wrong_height.y)) == ([71], [80])


def test_late_batch_adds_up_the_other_airports():
    seconds = pd.DataFrame({"second_india": ["2026-11-18 20:02:10", "2026-11-18 20:02:11"], "Delhi": [3, 0], "Mumbai": [1, 3], "Bengaluru": [4, 6],
                            "Hyderabad": [5, 0], "Kolkata": [1, 1], "Chennai": [2, 1]})
    chart = late_batch(seconds)
    hyderabad, others = chart.data
    assert list(hyderabad.x) == ["20:02:10", "20:02:11"]
    # 3 + 1 + 4 + 1 + 2 = 11 and 0 + 3 + 6 + 1 + 1 = 11
    assert (list(hyderabad.y), list(others.y)) == ([5, 0], [11, 11])
    assert chart.layout.xaxis.tickvals == ("20:02:10",)
