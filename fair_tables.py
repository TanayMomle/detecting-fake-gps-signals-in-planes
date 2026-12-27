"""The small tables of the fair test. fair_test.py puts them in order."""
import pandas as pd

from coverage import count_day, count_hours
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
