"""Compares the old way (three checks) with the new way (the model in place of the miss check) and decides which one stays.

    python src/model_results.py

It needs data/model.joblib from model.py and results/crowded_places.csv from jump_results.py.
"""
import joblib
import numpy as np
import pandas as pd

from all_checks import before_the_end, both_ways, caught_of, run_checks
from fake_results import FAKES, SEED, fake_groups
from jump_rule import find_jumps
from keep_rule import JUMP_SIZES_KM, decide
from load import cut_into_flights
from mark_days import count_airport_days, wrong_days
from miss_results import DELHI_DAYS, LIMIT_DAY, NORMAL_DAY, QUIET_DAYS, RESULTS, reports_of, save
from model import MODEL_FILE, answers, flights_of, model_alarms
from practice_marks import add_mark_4, compare_with_marks
from real_fakes import count_changes, count_checks, planes_at
from which_numbers import lost_catches
from wrong_alarms import count_each_check

PRACTICE_DAYS = sorted([NORMAL_DAY, LIMIT_DAY, *QUIET_DAYS, *DELHI_DAYS])
WAYS = "old_way", "new_way"
# one process for each group of fakes or day, four at once need about 3 GB of memory
AT_ONCE = 4


def check(flights, trained):
    """the alarms of each check, of the model and of both ways"""
    answer = answers(trained["models"], flights).average
    return both_ways(run_checks(flights), model_alarms(answer, trained["limits"].average, flights))


def count_group(group, copies, trained):
    found = check(copies, trained)
    return group | caught_of(found, FAKES, 100), group | caught_of(before_the_end(found, copies), FAKES, 100)


def count_fakes(flights, trained, seed=SEED):
    """how many of 100 made fakes each check and each way catches, with and without the way back"""
    rows = joblib.Parallel(n_jobs=AT_ONCE)(joblib.delayed(count_group)(*group, trained) for group in fake_groups(flights, seed))
    return [pd.DataFrame(part) for part in zip(*rows)]


def made_fakes(quiet, trained):
    whole, before = count_fakes(quiet, trained)
    save("model_fakes", whole.round(1))
    save("model_fakes_before_the_end", before.round(1))
    return whole, before


def quiet_days(quiet, trained):
    """wrong alarms of both ways, and of each of the five models alone with its own limit"""
    table = answers(trained["models"], quiet)
    alone = {name: model_alarms(table[name], limit, quiet) for name, limit in trained["limits"].items()}
    save("model_steadiness", count_each_check(quiet, alone).rename(columns={"check": "model"}))
    wrong = count_each_check(quiet, both_ways(run_checks(quiet), alone["average"]))
    save("model_wrong_alarms", wrong)
    return wrong.set_index("check").per_1000


def planes_behind(found, flights, jumpers):
    """the planes with an alarm. jumpers holds the planes of the jump rule, which also uses the pieces that are too short to be a flight"""
    planes = {check: set(flights.icao[flights.flight.isin(table.flight)]) for check, table in found.items()}
    return planes | {check: planes[check] | jumpers for check in ("jump_rule", *WAYS)}


def check_day(day, biggest, trained):
    """the planes at the biggest wrong place with the planes caught, and the planes in the best hour of each airport"""
    reports = reports_of(day)
    flights = cut_into_flights(reports).assign(day=day)
    found = check(flights, trained)
    caught = planes_behind(found, flights, set(find_jumps(reports).icao))
    return (planes_at(reports, biggest), caught), {way: count_airport_days(found[way], flights) for way in WAYS}


def practice_days(trained):
    biggest = pd.read_csv(RESULTS / "crowded_places.csv").iloc[0]
    results = joblib.Parallel(n_jobs=AT_ONCE)(joblib.delayed(check_day)(day, biggest, trained) for day in PRACTICE_DAYS)
    real = {day: planes for day, (planes, _) in zip(PRACTICE_DAYS, results) if day in DELHI_DAYS}
    save("model_real_fakes", count_checks(real).drop(columns="together"))
    changes = count_changes(real)
    save("model_lost_planes", pd.DataFrame([changes]))
    airports = {way: pd.concat([counts[way] for _, counts in results]) for way in WAYS}
    save("model_airport_days", pd.concat(airports, names=["way"]).reset_index())
    return changes["lost"], airports


def which_numbers(quiet, trained):
    columns = {}
    for group, copies in fake_groups(quiet):
        if group["size_km"] in JUMP_SIZES_KM:
            before, lost = lost_catches(trained["models"], trained["limits"].average, copies.assign(kind=group["kind"]), np.random.default_rng(SEED))
            columns[f"{group['kind']}_{group['size_km']}_km"] = {"caught before the mixing": before} | lost
    save("model_numbers", pd.DataFrame(columns).rename_axis("number").reset_index())


def main():
    trained = joblib.load(MODEL_FILE)
    quiet = flights_of(QUIET_DAYS)
    wrong_in_1000 = quiet_days(quiet, trained)
    whole, before = made_fakes(quiet, trained)
    lost, airports = practice_days(trained)
    marks = {way: add_mark_4(
        compare_with_marks(whole.assign(together=whole[way]), before.assign(together=before[way]), wrong_in_1000[way]),
        airports[way].size, len(wrong_days(airports[way]))) for way in WAYS}
    save("model_marks", pd.concat(marks, names=["way"]).round(2).reset_index("way"))
    save("model_decision", decide(marks["new_way"], whole, lost))
    which_numbers(quiet, trained)


if __name__ == "__main__":
    main()
