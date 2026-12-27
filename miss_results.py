"""Runs the miss check on the practice days and writes everything about the small fakes to results/.

    python miss_results.py
"""
from pathlib import Path

import pandas as pd

from clock_error import by_minute, reports_by_second
from jump_rule import find_jumps
from load import cut_into_flights, read_reports
from miss_check import alarms, find_misses, over_limit
from normal_miss import by_gap
from real_fakes import count_catches, planes_at
from wrong_alarms import count_alarms

RESULTS = Path("results")
# the only day used to see how big the miss normally is, see pass_marks.md
NORMAL_DAY = "2025-10-27"
# a quiet day on which planes in several cities go wrong in the same minute
CLOCK_DAY = "2025-10-29"
CLOCK_MINUTE = "2025-10-29 08:50:15", "2025-10-29 08:51:14"
QUIET_DAYS = "2025-10-29", "2025-11-06", "2025-11-07", "2025-11-08"
DELHI_DAYS = "2025-10-30", "2025-10-31", "2025-11-01", "2025-11-02", "2025-11-03", "2025-11-04", "2025-11-05"


def reports_of(day):
    return read_reports(f"data/{day}.parquet")


def misses_of(day):
    return find_misses(cut_into_flights(reports_of(day)))


def save(name, table):
    table.to_csv(RESULTS / f"{name}.csv", index=False)
    print(f"\n{name}.csv\n{table.to_string(index=False)}")


def main():
    save("miss_by_gap", by_gap(misses_of(NORMAL_DAY)))
    first = over_limit(misses_of(CLOCK_DAY))
    save("first_limit_minutes", by_minute(first))
    save("first_limit_misses", first.round({"km": 3, "along_seconds": 2, "across_km": 3}))
    save("clock_error_seconds", reports_by_second(reports_of(CLOCK_DAY), *CLOCK_MINUTE))
    quiet = {}
    for day in QUIET_DAYS:
        flights = cut_into_flights(reports_of(day))
        quiet[day] = flights.flight.nunique(), alarms(find_misses(flights))
    save("wrong_alarm_days", count_alarms(quiet))
    found = pd.concat(quiet[day][1] for day in QUIET_DAYS)
    save("wrong_alarms", found.round({"km": 3, "along_seconds": 2, "across_km": 3}))
    biggest = pd.read_csv(RESULTS / "crowded_places.csv").iloc[0]
    delhi = {}
    for day in DELHI_DAYS:
        reports = reports_of(day)
        caught = alarms(find_misses(cut_into_flights(reports)))
        delhi[day] = planes_at(reports, biggest), set(find_jumps(reports).icao), set(caught.icao)
    save("real_fakes", count_catches(delhi))


if __name__ == "__main__":
    main()
