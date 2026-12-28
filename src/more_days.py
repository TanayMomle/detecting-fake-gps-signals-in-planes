"""Checks that the jump rule catches nobody on the five extra days in data/more/ and writes results/more_days.csv.

    python src/more_days.py
"""
import pandas as pd

from coverage import count_day
from jump_rule import count_planes, find_jumps
from miss_results import reports_of, save

MORE_DAYS = "more/2025-10-22", "more/2025-10-23", "more/2025-10-24", "more/2025-10-25", "more/2025-10-26"


def describe(day, reports):
    """size of one day and how many different planes the jump rule catches on it"""
    everything = count_day(reports).set_index("airport").loc["all"]
    return {"day": day.removeprefix("more/")} | everything.to_dict() | {"caught_by_jump_rule": count_planes(find_jumps(reports))["all"]}


def main():
    save("more_days", pd.DataFrame([describe(day, reports_of(day)) for day in MORE_DAYS]))


if __name__ == "__main__":
    main()
