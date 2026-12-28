"""Runs every check on the same flights and counts the flights it catches."""
import pandas as pd

from drift_check import drift_alarms
from jump_rule import find_jumps
from miss_check import alarms, find_misses


def run_checks(flights):
    """for each check and for all together a table with the flight and the time of every alarm"""
    # the jump rule looks for the same plane, but here each flight counts alone
    jumps = find_jumps(flights.assign(icao=flights.flight))
    found = {
        "jump_rule": jumps[["icao", "time_2"]].set_axis(["flight", "time"], axis=1),
        "miss_check": alarms(find_misses(flights))[["flight", "time"]],
        "drift_check": drift_alarms(flights)[["flight", "time"]],
    }
    return found | {"together": pd.concat(found.values())}


def both_ways(found, model):
    """puts the alarms of the model next to the ones of run_checks

    The old way is the three checks together. In the new way the model takes the place of the miss check.
    """
    new = pd.concat([found["jump_rule"], found["drift_check"], model])
    checks = {check: table for check, table in found.items() if check != "together"}
    return checks | {"model": model, "old_way": found["together"], "new_way": new}


def before_the_end(found, copies):
    """only the alarms up to the last moved report, so without the way back to the true position"""
    end = copies[copies.fake].groupby("flight").time.max()
    return {check: table[table.time <= table.flight.map(end)] for check, table in found.items()}


def caught_of(found, flights, of):
    """how many flights each check catches, in 100 or in 1,000 flights"""
    return {check: table.flight.nunique() / flights * of for check, table in found.items()}
