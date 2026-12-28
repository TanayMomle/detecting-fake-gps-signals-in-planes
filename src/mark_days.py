"""Counts for each day and airport how many planes get an alarm within one hour. From 3 planes on the airport is marked (mark 4)."""
import numpy as np
import pandas as pd

from distance import AIRPORTS

# all from mark 4 in pass_marks.md
HOUR = pd.Timedelta(hours=1)
FEWEST_PLANES = 3
MUST_BE_MARKED = ["2025-10-30", "2025-10-31", "2025-11-01", "2025-11-02", "2025-11-03", "2025-11-04", "2025-11-05"]


def busiest_hour(alarms):
    """the start of the 60 minutes with the most different planes, and the number of these planes"""
    alarms = alarms.sort_values("time")
    # the best hour can be moved until it starts with an alarm, so it is enough to try each alarm as the start
    ends = np.searchsorted(alarms.time, alarms.time + HOUR, side="right")
    planes = [alarms.icao.iloc[start:end].nunique() for start, end in enumerate(ends)]
    best = int(np.argmax(planes))
    return alarms.time.iloc[best], planes[best]


def most_in_one_hour(alarms):
    """the most different planes with an alarm within 60 minutes"""
    return busiest_hour(alarms)[1] if len(alarms) else 0


def count_airport_days(alarms, flights):
    """one row for each day, one column for each airport. alarms has the flight and the time of each alarm"""
    facts = flights.drop_duplicates("flight").set_index("flight")[["day", "airport", "icao"]]
    # a check can give several alarms at the same moment
    alarms = alarms.drop_duplicates().join(facts, on="flight")
    table = pd.DataFrame(0, index=flights.day.unique(), columns=list(AIRPORTS))
    for (day, airport), group in alarms.groupby(["day", "airport"]):
        table.loc[day, airport] = most_in_one_hour(group)
    return table.rename_axis("day")


def unlike(counts, needed):
    """the airport days that are marked and may not be, or that are not marked and have to be. needed says which have to be"""
    wrong = ((counts >= FEWEST_PLANES) != needed).stack()
    return wrong.index[wrong].tolist()


def wrong_days(counts):
    """the airport days of the practice days that aren't marked as they should be"""
    needed = pd.DataFrame(False, index=counts.index, columns=counts.columns)
    needed.loc[needed.index.isin(MUST_BE_MARKED), "Delhi"] = True
    return unlike(counts, needed)


def days_unlike_the_judge(counts, events):
    """the same for days nobody knows. events has the planes that went wrong near each airport, from judge.py"""
    return unlike(counts, events >= FEWEST_PLANES)
