"""The fair test: runs both ways one time on days that nobody has searched before. The rules are in pass_marks.md.

    python src/fair_test.py FOLDER_WITH_DAY_FILES FOLDER_FOR_RESULTS

It needs data/model.joblib from model.py and results/model_marks.csv from model_results.py.
"""
import sys
from pathlib import Path

import joblib
import pandas as pd

from fair_tables import (caught_planes, compare_results, count_too_low, count_wrong_alarms, coverage, normal_flights,
                         planes_too_low)
from fake_results import join_days
from judge import count_events
from load import cut_into_flights, read_reports
from mark_days import count_airport_days, days_unlike_the_judge
from miss_results import RESULTS, save
from model import MODEL_FILE
from model_results import AT_ONCE, WAYS, check, count_fakes
from practice_marks import add_mark_4, compare_with_marks

# written down in pass_marks.md before the test
SEED = 2026


def check_days(flights, trained):
    """the alarms of each check and of both ways on all days"""
    parts = joblib.Parallel(n_jobs=AT_ONCE)(joblib.delayed(check)(day, trained) for _, day in flights.groupby("day"))
    return {name: pd.concat([part[name] for part in parts]) for name in parts[0]}


def run(days, trained, practice):
    """all tables of the fair test. days holds the reports of each day, practice the marks of the practice days for each way"""
    tables = {"coverage": coverage(days)}

    flights = join_days({day: cut_into_flights(reports) for day, reports in days.items()})
    found = check_days(flights, trained)
    counts = {way: count_airport_days(found[way], flights) for way in WAYS}
    tables["marked_airport_days"] = pd.concat(counts, names=["way"]).reset_index()
    normal = normal_flights(flights, counts["old_way"])

    whole, before = count_fakes(normal, trained, SEED)
    tables["made_fakes"], tables["made_fakes_before_the_end"] = whole.round(1), before.round(1)

    too_low = planes_too_low(days)
    wrong = count_wrong_alarms({"airport days without a mark": normal, "all airport days": flights}, found, too_low)
    tables["wrong_alarms"] = wrong.round(2)
    # the first group decides mark 3
    per_1000 = wrong.drop_duplicates("check").set_index("check").per_1000

    events = count_events(days)
    tables["judge"] = events.reset_index()
    marks = {way: add_mark_4(
        compare_with_marks(whole.assign(together=whole[way]), before.assign(together=before[way]), per_1000[way]),
        events.size, len(days_unlike_the_judge(counts[way], events))) for way in WAYS}

    tables["wrong_gps_heights"] = count_too_low(too_low, list(days), {way: caught_planes(flights, found[way]) for way in WAYS}).round(1)
    tables["marks"] = compare_results(practice, marks)
    return tables


def main(days_folder, results_folder):
    results = Path(results_folder)
    if any(results.glob("*.csv")):
        raise SystemExit(f"{results} already has a fair result, so nothing was run. The test runs one time on the closed days. "
                         "For a rehearsal on other days choose an empty folder.")
    files = sorted(Path(days_folder).glob("*.parquet"))
    if not files:
        raise SystemExit(f"No day files in {days_folder}. Give the folder that holds files like 2025-10-22.parquet.")
    if not Path(MODEL_FILE).exists():
        raise SystemExit(f"{MODEL_FILE} is not there. Make it with python src/model.py.")
    practice = dict(list(pd.read_csv(RESULTS / "model_marks.csv").groupby("way")))
    tables = run({file.stem: read_reports(file) for file in files}, joblib.load(MODEL_FILE), practice)
    # everything is written at the end, so a crash leaves no half result behind
    results.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        save(name, table, results)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Write it like this: python src/fair_test.py data/more results/rehearsal")
    main(*sys.argv[1:])
