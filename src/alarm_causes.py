"""Lists the wrong alarms one by one and adds the cause from alarm_causes.csv, which the lines of each flight show."""
import pandas as pd

from gps_height import height_difference
from one_plane import INDIA

CAUSES = "late time stamp", "one broken report", "wrong speed or direction", "real odd flying", "unknown"


def alarm_list(flights, found):
    """one row for each flight with an alarm: the checks that gave it, its first alarm and the lowest height difference"""
    each = pd.concat([table.assign(check=check) for check, table in found.items() if check != "together"])
    alarms = each.groupby("flight").agg(
        checks=("check", lambda checks: " and ".join(checks.unique())), first=("time", "min")).reset_index()
    facts = flights.drop_duplicates("flight")[["flight", "day", "icao", "airport"]]
    lowest = height_difference(flights).groupby(flights.flight).min().rename("lowest_difference_ft")
    alarms = alarms.merge(facts, on="flight").join(lowest, on="flight")
    return alarms.assign(first_alarm_india=(alarms["first"] + INDIA).dt.strftime("%H:%M:%S")).sort_values(["day", "icao"])[
        ["day", "icao", "airport", "checks", "first_alarm_india", "lowest_difference_ft"]].reset_index(drop=True)


def add_causes(alarms, causes):
    table = alarms.merge(causes, on=["day", "icao"], how="left")
    missing = table[~table.cause.isin(CAUSES)]
    if len(missing):
        raise SystemExit(f"alarm_causes.csv has no valid cause for {missing.day.iloc[0]} {missing.icao.iloc[0]}. "
                         f"Read its lines and add one of these: {', '.join(CAUSES)}.")
    return table


def count_causes(table):
    return table.cause.value_counts().reindex(CAUSES, fill_value=0).rename_axis("cause").reset_index(name="alarms")
