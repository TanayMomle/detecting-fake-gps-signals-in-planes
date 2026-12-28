"""Counts the wrong alarms on the quiet days."""
import pandas as pd


def count_alarms(days):
    """takes for each day its number of flights and its alarms, gives one row for each day and one for all together"""
    table = pd.DataFrame([
        {"day": day, "flights": flights, "flights_with_alarm": alarms.flight.nunique()} for day, (flights, alarms) in days.items()])
    table.loc[len(table)] = ["all", table.flights.sum(), table.flights_with_alarm.sum()]
    return table.assign(per_1000=(table.flights_with_alarm / table.flights * 1000).round(2))


def count_each_check(flights, found):
    """takes normal flights of several days and the alarms of each check, gives one row for each check"""
    day = flights.groupby("flight").day.first()
    rows = []
    for check, table in found.items():
        caught = day[day.index.isin(table.flight)]
        rows.append({"check": check} | {name: (caught == name).sum() for name in day.unique()}
                    | {"all_days": len(caught), "per_1000": round(len(caught) / len(day) * 1000, 2)})
    return pd.DataFrame(rows)
