"""Tests all checks on made fakes, on normal flights and on real fakes and writes the results to results/.

    python fake_results.py

It needs results/crowded_places.csv, so run jump_results.py first.
"""
import numpy as np
import pandas as pd

from all_checks import before_the_end, caught_of, run_checks
from drift_check import drift_alarms
from jump_rule import find_jumps
from load import cut_into_flights
from made_fakes import make_fakes
from miss_check import alarms, find_misses
from miss_results import DELHI_DAYS, QUIET_DAYS, RESULTS, reports_of, save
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


def made_fakes(flights):
    rng = np.random.default_rng(SEED)
    whole, before = [], []
    for kind in KINDS:
        for size in SIZES_KM:
            copies = make_fakes(flights, kind, size, FAKES, rng)
            found = run_checks(copies)
            group = {"kind": kind, "size_km": size, "fakes": FAKES}
            whole.append(group | caught_of(found, FAKES, 100))
            before.append(group | caught_of(before_the_end(found, copies), FAKES, 100))
    save("made_fakes", pd.DataFrame(whole).round(1))
    save("made_fakes_before_the_end", pd.DataFrame(before).round(1))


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
    quiet = join_days({day: cut_into_flights(reports_of(day)) for day in QUIET_DAYS})
    made_fakes(quiet)
    save("wrong_alarms_each_check", count_each_check(quiet, run_checks(quiet)))
    real_planes()


if __name__ == "__main__":
    main()
