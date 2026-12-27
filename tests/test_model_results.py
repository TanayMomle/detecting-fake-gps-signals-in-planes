import pandas as pd

from model_results import PRACTICE_DAYS, planes_behind


def test_planes_behind():
    # flights 1 and 2 are plane a, flight 3 is plane b, flight 4 is plane c. Plane d jumped in a piece that is too short to be a flight
    flights = pd.DataFrame({"flight": [1, 2, 3, 4], "icao": ["a", "a", "b", "c"]})
    found = {check: pd.DataFrame({"flight": numbers}) for check, numbers in {
        "jump_rule": [1], "miss_check": [3], "drift_check": [], "model": [2, 4], "old_way": [1, 3], "new_way": [1, 2, 4]}.items()}
    assert planes_behind(found, flights, {"a", "d"}) == {
        "jump_rule": {"a", "d"}, "miss_check": {"b"}, "drift_check": set(), "model": {"a", "c"}, "old_way": {"a", "b", "d"}, "new_way": {"a", "c", "d"}}


def test_practice_days():
    assert len(PRACTICE_DAYS) == 13
    assert (PRACTICE_DAYS[0], PRACTICE_DAYS[-1]) == ("2025-10-27", "2025-11-08")
