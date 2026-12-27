"""Counts the wrong alarms on the quiet days."""
import pandas as pd


def count_alarms(days):
    """takes for each day its number of flights and its alarms, gives one row for each day and one for all together"""
    table = pd.DataFrame([
        {"day": day, "flights": flights, "flights_with_alarm": alarms.flight.nunique()} for day, (flights, alarms) in days.items()])
    table.loc[len(table)] = ["all", table.flights.sum(), table.flights_with_alarm.sum()]
    return table.assign(per_1000=(table.flights_with_alarm / table.flights * 1000).round(2))
