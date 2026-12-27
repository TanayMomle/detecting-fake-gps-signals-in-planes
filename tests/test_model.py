import numpy as np
import pandas as pd
import pytest

from features import pair_numbers
from miss_results import DELHI_DAYS, QUIET_DAYS
from model import LIMIT_DAYS, TRAINING_DAYS, answers, find_limits, model_alarms, train


class Fixed:
    """answers with a fixed number for each pair, so that the average can be worked out by hand"""

    def __init__(self, *sure):
        self.sure = np.array(sure)

    def predict_proba(self, numbers):
        return np.column_stack([1 - self.sure[:len(numbers)], self.sure[:len(numbers)]])


def flight(number, north_km, east_km=0.0):
    # a plane that claims 100 knots to the north, with a report every 10 seconds, so 0.5144 km in each step
    steps = np.arange(len(north_km))
    return pd.DataFrame({
        "icao": "800001", "airport": "Delhi", "flight": number, "time": pd.Timestamp("2025-10-25") + pd.to_timedelta(steps * 10, unit="s"),
        "lat": 28.0 + (steps * 0.51444 + np.array(north_km)) / 111.195, "lon": 77.0 + np.array(east_km) / 98.18, "speed_kt": 100.0,
        "direction_deg": 0.0, "height_ft": 3000.0})


def test_average():
    # 1 km to the side and back. 0.2 and 0.6 make 0.4, 1 and 0.5 make 0.75
    table = answers({"model 1": Fixed(0.2, 1.0), "model 2": Fixed(0.6, 0.5)}, flight(1, [0, 0, 0], [0, 1, 0]))
    assert table.index.tolist() == [1, 2]
    assert table.average.tolist() == pytest.approx([0.4, 0.75])


def test_late_time_stamp_gets_no_answer():
    # 1 km further on its own path is 19 seconds at 100 knots, so a late time stamp can explain it. 1 km to the side is no time stamp
    ahead, side = flight(1, [0, 1]), flight(2, [0, 0], [0, 1])
    assert answers({"model 1": Fixed(0.9)}, ahead).empty
    # a plane right on its path is left out as well
    assert answers({"model 1": Fixed(0.9)}, flight(1, [0, 0])).empty
    assert len(answers({"model 1": Fixed(0.9)}, side)) == 1


def test_limits():
    # 4,000 flights with one pair each, so 2 may get an alarm and the third highest answer is the limit
    flights = pd.DataFrame({"flight": np.arange(4000), "time": pd.Timestamp("2025-10-25")})
    table = pd.DataFrame({"one": np.arange(4000) / 4000, "average": 0.1})
    table.loc[[5, 6, 7], "average"] = [0.7, 0.9, 0.8]
    limits = find_limits(table, flights)
    assert limits.to_dict() == {"one": 3997 / 4000, "average": 0.7}
    assert model_alarms(table.average, limits.average, flights).flight.tolist() == [6, 7]
    assert model_alarms(table.one, limits.one, flights).flight.tolist() == [3998, 3999]


def test_only_the_highest_answer_of_a_flight_counts():
    # flight 1 has two high answers and a low one, and counts once with 0.9. With 2,000 flights 1 may get an alarm, so flight 2 sets the limit
    flights = pd.DataFrame({"flight": [1, 1, 1, *range(2, 2001)], "time": pd.Timestamp("2025-10-25")})
    table = pd.DataFrame({"average": [0.9, 0.8, 0.05, 0.6] + [0.1] * 1998})
    assert find_limits(table, flights).average == 0.6


def test_training():
    # 200 planes on their true path. The model has to tell a jump of 20 km to the side from a normal pair
    flights = pd.concat([flight(number, np.zeros(61)) for number in range(200)], ignore_index=True)
    model, again = train(flights, 1), train(flights, 1)
    jump = flight(1, np.zeros(4), [0, 0, 20, 20])
    normal, away, normal_again = model.predict_proba(pair_numbers(jump))[:, 1]
    assert away > 0.9 and normal < 0.1 and normal_again < 0.1
    # all 250 rounds, and the same seed gives the same model
    assert model.n_iter_ == 250 and model.learning_rate == 0.08 and model.min_samples_leaf == 60
    assert again.predict_proba(pair_numbers(jump))[:, 1].tolist() == [normal, away, normal_again]


def test_each_day_has_one_use():
    # 4 days for training, 3 for the limit and 11 for the tests are 18 different days
    assert len({*TRAINING_DAYS, *LIMIT_DAYS, *QUIET_DAYS, *DELHI_DAYS}) == 4 + 3 + 4 + 7
