"""Compares two opinions plane by plane: the alarms of the three checks and the planes with a wrong GPS height."""
import pandas as pd

from distance import nearest_airport
from gps_height import wrong_heights

GROUPS = {"both": (True, True), "caught_only": (True, False), "wrong_height_only": (False, True), "neither": (False, False)}


def opinions(reports, flights, alarms):
    """one row for each plane of one day at each airport it was near, with what both opinions say

    A caught plane counts for the airport of its flight, like in mark 4. A wrong height counts for the airport nearest
    to the report that has it, because such a report can be in a piece that is too short to be a flight.
    """
    places = pd.DataFrame({"airport": nearest_airport(reports.lat, reports.lon)[0], "icao": reports.icao})
    caught = flights.loc[flights.flight.isin(alarms.flight), ["airport", "icao"]]
    planes = pd.MultiIndex.from_frame(places.drop_duplicates())
    return planes.to_frame(index=False).assign(
        caught=planes.isin(pd.MultiIndex.from_frame(caught)),
        wrong_height=planes.isin(pd.MultiIndex.from_frame(places.loc[wrong_heights(reports).index])))


def count_opinions(planes, airports):
    """for each airport the planes seen, caught and with a wrong GPS height"""
    counts = planes.groupby("airport").agg(planes=("icao", "size"), caught=("caught", "sum"), wrong_height=("wrong_height", "sum"))
    return counts.reindex(airports, fill_value=0).rename_axis("airport").reset_index()


def four_groups(days):
    """takes for each day the planes near one airport, gives one row for each day and one for all days"""
    table = pd.DataFrame([
        {"day": day} | {group: int(((planes.caught == caught) & (planes.wrong_height == wrong)).sum())
                        for group, (caught, wrong) in GROUPS.items()}
        for day, planes in days.items()])
    table.loc[len(table)] = ["all", *table.drop(columns="day").sum()]
    return table.assign(caught_of_100=(100 * table.both / (table.both + table.wrong_height_only)).round(1))
