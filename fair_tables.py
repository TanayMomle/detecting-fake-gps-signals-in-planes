"""The small tables of the fair test. fair_test.py puts them in order."""
import pandas as pd

from coverage import count_day, count_hours
from gps_height import wrong_heights
from mark_days import FEWEST_PLANES


def coverage(days):
    """planes, reports, flights and hours without any report, for each day and airport. days holds the reports of each day"""
    tables = []
    for day, reports in days.items():
        hours = count_hours(reports)
        empty = hours[hours.state == "no data"].airport.value_counts()
        # at all airports together an hour is empty when no airport has a report
        empty["all"] = 24 - reports.time.dt.hour.nunique()
        table = count_day(reports)
        tables.append(table.assign(day=day, hours_without_data=table.airport.map(empty).fillna(0).astype(int)))
    return pd.concat(tables, ignore_index=True)[["day", "airport", "planes", "reports", "flights", "hours_without_data"]]


def normal_flights(flights, counts):
    """the flights of all airport days that aren't marked. counts has the most planes caught within one hour"""
    marked = (counts >= FEWEST_PLANES).stack()
    facts = flights.drop_duplicates("flight")
    in_marked = pd.MultiIndex.from_frame(facts[["day", "airport"]]).isin(marked.index[marked])
    return flights[flights.flight.isin(facts.flight[~in_marked])]


def planes_too_low(days):
    """the day and the id of each plane that sent a wrong GPS height, also in pieces that are too short to be a flight"""
    planes = [pd.DataFrame({"day": day, "icao": wrong_heights(reports).icao.unique()}) for day, reports in days.items()]
    return pd.MultiIndex.from_frame(pd.concat(planes))


def caught_planes(flights, alarms):
    """the day and the id of each plane with an alarm in one of these flights. A plane counts once a day"""
    facts = flights.drop_duplicates("flight")
    return pd.MultiIndex.from_frame(facts.loc[facts.flight.isin(alarms.flight), ["day", "icao"]].drop_duplicates())


def count_wrong_alarms(groups, found, too_low):
    """for each group of flights and each check the flights with an alarm, and how many of their planes had a wrong GPS height"""
    rows = []
    for group, flights in groups.items():
        numbers = flights.flight.unique()
        for check, alarms in found.items():
            caught = alarms.flight[alarms.flight.isin(numbers)].nunique()
            planes = caught_planes(flights, alarms)
            rows.append({"flights_of": group, "check": check, "flights": len(numbers), "flights_with_alarm": caught,
                         "per_1000": caught / len(numbers) * 1000, "planes_with_alarm": len(planes),
                         "with_a_wrong_gps_height": planes.isin(too_low).sum()})
    return pd.DataFrame(rows)
