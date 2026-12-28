"""Tests all checks on made fakes, on normal flights and on real fakes and writes the results to results/.

    python src/fake_results.py

It needs results/crowded_places.csv, so run python src/jump_results.py first.
"""
import numpy as np
import pandas as pd

from all_checks import before_the_end, caught_of, run_checks
from chart import draw
from drift_check import LIMIT_KM, drift_alarms, drift_km
from final_limit import lowest_limit
from jump_rule import find_jumps
from load import cut_into_flights
from made_fakes import make_fakes
from miss_check import alarms, find_misses, over_limit
from miss_results import CLOCK_DAY, CLOCK_ERROR, DELHI_DAYS, LIMIT_DAY, QUIET_DAYS, RESULTS, between, reports_of, save
from practice_marks import compare_with_marks
from real_fakes import count_checks, planes_at
from wrong_alarms import count_each_check

KINDS = "jump", "drift"
SIZES_KM = 0.5, 1, 2, 3, 5, 8, 12, 20, 40, 80
FAKES = 1500
# any number works, but it has to stay the same so that everybody gets the same fakes
SEED = 1


def join_days(days):
    """all flights in one table. Flight numbers start again every day, so each flight gets a new one"""
    flights = pd.concat([table.assign(day=day) for day, table in days.items()], ignore_index=True)
    return flights.assign(flight=flights.groupby(["day", "flight"]).ngroup())


def fake_groups(flights, seed=SEED):
    """the 20 groups of made fakes. The same seed gives the same fakes in the same order"""
    rng = np.random.default_rng(seed)
    for kind in KINDS:
        for size in SIZES_KM:
            yield {"kind": kind, "size_km": size, "fakes": FAKES}, make_fakes(flights, kind, size, FAKES, rng)


def made_fakes(flights):
    whole, before = [], []
    for group, copies in fake_groups(flights):
        found = run_checks(copies)
        whole.append(group | caught_of(found, FAKES, 100))
        before.append(group | caught_of(before_the_end(found, copies), FAKES, 100))
    whole, before = pd.DataFrame(whole).round(1), pd.DataFrame(before).round(1)
    save("made_fakes", whole)
    save("made_fakes_before_the_end", before)
    draw(whole).savefig(RESULTS / "made_fakes.png")
    return whole, before


def highest_sums(flights):
    """the highest sum of misses of each flight"""
    return pd.Series(drift_km(flights)).groupby(flights.flight).max()


def drift_limit():
    flights = cut_into_flights(reports_of(LIMIT_DAY))
    highest = highest_sums(flights)
    limit = lowest_limit(highest, len(highest))
    if limit != LIMIT_KM:
        raise SystemExit(f"{LIMIT_DAY} gives {limit} km, but drift_check.py uses {LIMIT_KM}. Change LIMIT_KM or look at what changed in the data.")
    flights = cut_into_flights(reports_of(CLOCK_DAY))
    late = between(over_limit(find_misses(flights)), *CLOCK_ERROR).flight
    sums = between(flights.assign(sum_km=drift_km(flights)), *CLOCK_ERROR)
    save("drift_facts", pd.DataFrame({
        "28 October, flights": len(highest),
        "28 October, limit in km": limit,
        "28 October, flights with an alarm": (highest > limit).sum(),
        "28 October, middle value of the highest sum in km": highest.median().round(2),
        "29 October 08:50 and 08:51, planes with a late time stamp": late.nunique(),
        "29 October 08:50 and 08:51, their highest sum in km": sums[sums.flight.isin(late)].sum_km.max().round(2),
        "29 October 08:50 and 08:51, highest sum of all planes in km": sums.sum_km.max().round(2),
    }.items(), columns=["fact", "value"]))


def real_planes():
    biggest = pd.read_csv(RESULTS / "crowded_places.csv").iloc[0]
    days = {}
    for day in DELHI_DAYS:
        reports = reports_of(day)
        flights = cut_into_flights(reports)
        days[day] = planes_at(reports, biggest), {
            # the jump rule also uses the pieces that are too short to be a flight
            "jump_rule": set(find_jumps(reports).icao),
            "miss_check": set(alarms(find_misses(flights)).icao),
            "drift_check": set(drift_alarms(flights).icao),
        }
    save("real_fakes_each_check", count_checks(days))


def main():
    drift_limit()
    quiet = join_days({day: cut_into_flights(reports_of(day)) for day in QUIET_DAYS})
    wrong = count_each_check(quiet, run_checks(quiet))
    save("wrong_alarms_each_check", wrong)
    save("practice_marks", compare_with_marks(*made_fakes(quiet), wrong.set_index("check").per_1000["together"]))
    real_planes()


if __name__ == "__main__":
    main()
