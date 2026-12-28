"""The judge for mark 4: counts the planes whose GPS height went wrong near an airport. The checks never use this height.

    python src/judge.py

It tries the judge on the 18 days we know and writes results/judge.csv.
"""
import pandas as pd

from distance import AIRPORTS, nearest_airport
from gps_height import height_difference, wrong_heights
from load import SILENCE
from miss_results import reports_of, save
from model_results import PRACTICE_DAYS
from more_days import MORE_DAYS


def went_wrong(reports):
    """the reports with a wrong GPS height where the last one before it was normal and at most 15 minutes old"""
    both = reports[height_difference(reports).notna()]
    wrong = both.index.isin(wrong_heights(both).index)
    before = both.assign(normal=~wrong).shift()
    # a plane that arrives with a wrong height has no normal one before it, so it doesn't count
    return both[wrong & before.normal.eq(True) & (both.icao == before.icao) & (both.time - before.time <= SILENCE)]


def count_events(days):
    """takes the reports of each day, gives one row for each day with the planes that went wrong near each airport"""
    table = pd.DataFrame(0, index=list(days), columns=list(AIRPORTS))
    for day, reports in days.items():
        moments = went_wrong(reports)
        planes = moments.groupby(nearest_airport(moments.lat, moments.lon)[0]).icao.nunique()
        table.loc[day, planes.index] = planes
    return table.rename_axis("day")


def main():
    counts = count_events({day.removeprefix("more/"): reports_of(day) for day in sorted([*PRACTICE_DAYS, *MORE_DAYS])})
    save("judge", counts.sort_index().reset_index())


if __name__ == "__main__":
    main()
