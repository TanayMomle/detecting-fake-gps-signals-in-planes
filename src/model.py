"""Trains the model on four normal days with made fakes and sets its limit on three other days.

    python src/model.py

The model goes to data/model.joblib, which stays out of git because this command makes the same one again.
Its limits go to results/model_limits.csv.
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from clock_error import is_clock_error
from fake_results import join_days
from features import pair_numbers
from final_limit import highest_without_alarm
from load import cut_into_flights
from miss_check import miss_table
from miss_results import reports_of, save
from training_fakes import fake_pairs, put_fakes

# each day has one use, see pass_marks.md
TRAINING_DAYS = "more/2025-10-22", "more/2025-10-23", "more/2025-10-24", "2025-10-27"
LIMIT_DAYS = "more/2025-10-25", "more/2025-10-26", "2025-10-28"
MODEL_FILE = "data/model.joblib"
# one seed for each of the five models. Any numbers work, but they have to stay the same. The test fakes use seed 1
SEEDS = 11, 12, 13, 14, 15
# 250 small trees that each correct a little (0.08) of what is still wrong. A rule has to hold for 60 pairs or more,
# so that a tree can't learn a single flight by heart. These three were set before the first training
ROUNDS, LEARNING_RATE, FEWEST_PAIRS = 250, 0.08, 60
# three models at once need about 3 GB of memory. The result is the same with one at a time
AT_ONCE = 3


def flights_of(days):
    return join_days({day: cut_into_flights(reports_of(day)) for day in days})


def train(flights, seed):
    copies = put_fakes(flights, np.random.default_rng(seed))
    numbers = pair_numbers(copies)
    # without early_stopping=False the training may end before round 250
    trees = HistGradientBoostingClassifier(max_iter=ROUNDS, learning_rate=LEARNING_RATE, min_samples_leaf=FEWEST_PAIRS,
                                           early_stopping=False, random_state=seed)
    return trees.fit(numbers, fake_pairs(copies)[numbers.index])


def ask(models, numbers):
    """how sure each model is that a pair is fake, from 0 to 1, and the average of all models"""
    table = pd.DataFrame({name: model.predict_proba(numbers)[:, 1] for name, model in models.items()}, index=numbers.index)
    return table.assign(average=table.mean(axis=1))


def answers(models, flights):
    """the answers for each pair, with the row number of its later report. Pairs that a late time stamp can explain are left out"""
    numbers = pair_numbers(flights)
    return ask(models, numbers[~is_clock_error(miss_table(flights))[numbers.index]])


def find_limits(table, flights):
    """for each model and for the average the answer that has to be passed for an alarm"""
    highest = table.groupby(flights.flight[table.index]).max()
    return highest.apply(highest_without_alarm, flights=flights.flight.nunique())


def model_alarms(answer, limit, flights):
    """the reports where one column of the answers is over its limit"""
    return flights.loc[answer.index[answer > limit], ["flight", "time"]]


def main():
    flights = flights_of(TRAINING_DAYS)
    trained = joblib.Parallel(n_jobs=AT_ONCE)(joblib.delayed(train)(flights, seed) for seed in SEEDS)
    models = {f"model {number}": model for number, model in enumerate(trained, 1)}
    flights = flights_of(LIMIT_DAYS)
    table = answers(models, flights)
    limits = find_limits(table, flights)
    joblib.dump({"models": models, "limits": limits}, MODEL_FILE)
    save("model_limits", pd.DataFrame({
        "limit": limits, "flights": flights.flight.nunique(),
        "flights_with_alarm": [model_alarms(table[name], limits[name], flights).flight.nunique() for name in table],
    }).rename_axis("model").reset_index())


if __name__ == "__main__":
    main()
