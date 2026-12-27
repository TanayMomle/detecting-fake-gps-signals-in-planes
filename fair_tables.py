"""The small tables of the fair test. fair_test.py puts them in order."""
import pandas as pd

from coverage import count_day, count_hours
from gps_height import wrong_heights
from mark_days import FEWEST_PLANES
from practice_marks import STATE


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


def count_too_low(too_low, days, caught):
    """for each day and all together the planes with a wrong GPS height, and how many of them each way catches"""
    table = pd.DataFrame({"planes": 1} | {way: too_low.isin(planes).astype(int) for way, planes in caught.items()}, index=too_low.get_level_values("day"))
    table = table.groupby(level="day").sum().reindex(days, fill_value=0)
    table.loc["all"] = table.sum()
    # a day without such a plane has no share, so it stays empty
    shares = {f"{way}_of_100": 100 * table[way] / table.planes.where(table.planes > 0) for way in caught}
    return table.assign(**shares).rename_axis("day").reset_index()


def results_as_text(marks):
    """mark 4 gets the number of airport days with it, because the practice days and the closed days have different numbers of them"""
    airport_days = marks.needed.str.extract(r"^all (\d+)$")[0]
    return marks.result.map("{:.2f}".format).where(airport_days.isna(), marks.result.map("{:.0f}".format) + " of " + airport_days)


def compare_results(practice, fair):
    """one row for each mark. Both take a table of the marks for each way, the first way is the official one"""
    official = next(iter(fair.values()))
    table = official[["mark"]].assign(needed=official.needed.str.replace(r"^all \d+$", "all", regex=True))
    for way, marks in fair.items():
        table[f"{way}_practice"] = results_as_text(practice[way]).to_numpy()
        table[f"{way}_fair"] = results_as_text(marks)
        table[f"{way}_state"] = marks.state.map({STATE[True]: "passed", STATE[False]: "failed"})
    return table
