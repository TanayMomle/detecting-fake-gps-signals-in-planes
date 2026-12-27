"""Tests both checks on planes that surely claimed a wrong position: the ones at the biggest crowded place."""
import pandas as pd

from crowded_places import CLOSE_KM
from distance import distance_km


def planes_at(reports, place):
    """ids of the planes that claimed to be within 5 km of the place"""
    return set(reports.icao[distance_km(reports.lat, reports.lon, place.lat, place.lon) <= CLOSE_KM])


def count_catches(days):
    """takes for each day the planes at the place and the planes caught by each check, gives one row for each day"""
    table = pd.DataFrame([{
        "day": day,
        "planes": len(there),
        "jump_rule": len(there & jump),
        "miss_check": len(there & miss),
        "together": len(there & (jump | miss)),
        "missed_by_jump_rule": len(there - jump),
        "of_these_miss_check": len((there - jump) & miss),
    } for day, (there, jump, miss) in days.items()])
    table.loc[len(table)] = ["all", *table.drop(columns="day").sum()]
    return table


def count_checks(days):
    """takes for each day the planes at the place and for each check the planes it caught, gives one row for each day"""
    table = pd.DataFrame([
        {"day": day, "planes": len(there)} | {check: len(there & caught) for check, caught in checks.items()}
        | {"together": len(there & set().union(*checks.values()))}
        for day, (there, checks) in days.items()])
    table.loc[len(table)] = ["all", *table.drop(columns="day").sum()]
    return table


def count_changes(days):
    """planes at the place that only the old way catches, and planes that only the new way catches"""
    return {
        "lost": sum(len(there & checks["old_way"] - checks["new_way"]) for there, checks in days.values()),
        "won": sum(len(there & checks["new_way"] - checks["old_way"]) for there, checks in days.values()),
    }
