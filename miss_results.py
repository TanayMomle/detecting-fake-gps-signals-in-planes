"""Runs the miss check on the practice days and writes everything about the small fakes to results/.

    python miss_results.py
"""
from pathlib import Path

from load import cut_into_flights, read_reports
from miss_check import find_misses
from normal_miss import by_gap

RESULTS = Path("results")
# the only day used to see how big the miss normally is, see pass_marks.md
NORMAL_DAY = "2025-10-27"


def misses_of(day):
    return find_misses(cut_into_flights(read_reports(f"data/{day}.parquet")))


def save(name, table):
    table.to_csv(RESULTS / f"{name}.csv", index=False)
    print(f"\n{name}.csv\n{table.to_string(index=False)}")


def main():
    save("miss_by_gap", by_gap(misses_of(NORMAL_DAY)))


if __name__ == "__main__":
    main()
