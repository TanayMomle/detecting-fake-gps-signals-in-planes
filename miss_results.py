"""Runs the miss check on the practice days and writes everything about the small fakes to results/.

    python miss_results.py
"""
from pathlib import Path

from clock_error import by_minute, reports_by_second
from load import cut_into_flights, read_reports
from miss_check import find_misses, over_limit
from normal_miss import by_gap

RESULTS = Path("results")
# the only day used to see how big the miss normally is, see pass_marks.md
NORMAL_DAY = "2025-10-27"
# a quiet day on which planes in several cities go wrong in the same minute
CLOCK_DAY = "2025-10-29"
CLOCK_MINUTE = "2025-10-29 08:50:15", "2025-10-29 08:51:14"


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


if __name__ == "__main__":
    main()
