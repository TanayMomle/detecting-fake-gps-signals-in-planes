"""Runs the miss check on the practice days and writes everything about the small fakes to results/.

    python src/miss_results.py

It needs results/crowded_places.csv, so run python src/jump_results.py first.
"""
from pathlib import Path

import pandas as pd

from clock_error import by_minute, is_clock_error, reports_by_second
from final_limit import factor_for
from jump_rule import find_jumps
from load import cut_into_flights, read_reports
from miss_check import FINAL_FACTOR, alarms, find_misses, over_limit
from normal_miss import by_gap
from one_plane import INDIA
from real_fakes import count_catches, planes_at
from wrong_alarms import count_alarms

RESULTS = Path("results")
# each day has one use, see pass_marks.md
NORMAL_DAY = "2025-10-27"
LIMIT_DAY = "2025-10-28"
QUIET_DAYS = "2025-10-29", "2025-11-06", "2025-11-07", "2025-11-08"
DELHI_DAYS = "2025-10-30", "2025-10-31", "2025-11-01", "2025-11-02", "2025-11-03", "2025-11-04", "2025-11-05"
# a quiet day on which planes in several cities go wrong in the same minute
CLOCK_DAY = "2025-10-29"
CLOCK_ERROR = "2025-10-29 08:50", "2025-10-29 08:52"
SECONDS_SHOWN = "2025-10-29 08:50:15", "2025-10-29 08:51:14"
ROUNDED = {"km": 3, "along_seconds": 2, "across_km": 3}


def reports_of(day):
    return read_reports(f"data/{day}.parquet")


def misses_of(day):
    return find_misses(cut_into_flights(reports_of(day)))


def save(name, table, folder=RESULTS):
    table.to_csv(folder / f"{name}.csv", index=False)
    print(f"\n{name}.csv\n{table.to_string(index=False)}")


def between(misses, start, end):
    """the misses from start up to but not including end, both in Indian time"""
    time = misses.time + INDIA
    return misses[(time >= start) & (time < end)]


def clock_error():
    first = over_limit(misses_of(CLOCK_DAY))
    left = first[~is_clock_error(first)]
    minutes = between(first, *CLOCK_ERROR)
    save("first_limit_minutes", by_minute(first))
    save("first_limit_misses", first.round(ROUNDED))
    save("clock_error_seconds", reports_by_second(reports_of(CLOCK_DAY), *SECONDS_SHOWN))
    return {
        "29 October, misses over the first limit": len(first),
        "29 October, flights with such a miss": first.flight.nunique(),
        "08:50 and 08:51, misses over the first limit": len(minutes),
        "08:50 and 08:51, flights with such a miss": minutes.flight.nunique(),
        "08:50 and 08:51, most km to the side": round(minutes.across_km.max(), 3),
        "08:50 and 08:51, most seconds behind": round(-minutes.along_seconds.min(), 2),
        "08:50 and 08:51, most seconds ahead": round(minutes.along_seconds.max(), 2),
        "29 October, misses left after the clock rule": len(left),
        "29 October, flights left after the clock rule": left.flight.nunique(),
        "08:50 and 08:51, misses left after the clock rule": len(between(left, *CLOCK_ERROR)),
    }


def final_limit():
    flights = cut_into_flights(reports_of(LIMIT_DAY))
    misses, count = find_misses(flights), flights.flight.nunique()
    factor = factor_for(misses, count)
    if factor != FINAL_FACTOR:
        raise SystemExit(f"{LIMIT_DAY} gives {factor}, but miss_check.py uses {FINAL_FACTOR}. Change FINAL_FACTOR or look at what changed in the data.")
    return {
        "28 October, flights": count,
        "28 October, number for the final limit": factor,
        "28 October, flights with an alarm": alarms(misses).flight.nunique(),
    }


def quiet_days():
    days = {}
    for day in QUIET_DAYS:
        flights = cut_into_flights(reports_of(day))
        days[day] = flights.flight.nunique(), alarms(find_misses(flights))
    save("wrong_alarm_days", count_alarms(days))
    save("wrong_alarms", pd.concat(found for _, found in days.values()).round(ROUNDED))


def delhi_days():
    biggest = pd.read_csv(RESULTS / "crowded_places.csv").iloc[0]
    days = {}
    for day in DELHI_DAYS:
        reports = reports_of(day)
        found = alarms(find_misses(cut_into_flights(reports)))
        days[day] = planes_at(reports, biggest), set(find_jumps(reports).icao), set(found.icao)
    save("real_fakes", count_catches(days))


def main():
    save("miss_by_gap", by_gap(misses_of(NORMAL_DAY)))
    facts = clock_error() | final_limit()
    save("miss_facts", pd.DataFrame(facts.items(), columns=["fact", "value"]))
    quiet_days()
    delhi_days()


if __name__ == "__main__":
    main()
