"""Tests all checks on made fakes and on normal flights and writes the results to results/.

    python fake_results.py
"""
import numpy as np
import pandas as pd

from all_checks import before_the_end, caught_of, run_checks
from load import cut_into_flights
from made_fakes import make_fakes
from miss_results import QUIET_DAYS, reports_of, save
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


def main():
    quiet = join_days({day: cut_into_flights(reports_of(day)) for day in QUIET_DAYS})
    made_fakes(quiet)
    save("wrong_alarms_each_check", count_each_check(quiet, run_checks(quiet)))


if __name__ == "__main__":
    main()
