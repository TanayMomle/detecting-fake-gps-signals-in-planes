"""The 11 numbers that the trained model gets for each two reports in a row."""
import numpy as np
import pandas as pd

from distance import distance_km
from drift_check import LONGEST_GAP_SECONDS, drift_km
from miss_check import miss_table


def pair_numbers(flights):
    """one row for each report that has an earlier one in its flight. The row keeps the number that this report has in flights

    A number that can't be worked out stays empty, for example the miss of a plane that sends no speed.
    The GPS height, nic and nac_p are left out on purpose, so that they stay a check from outside.
    """
    before = flights[["lat", "lon", "speed_kt", "direction_deg"]].shift()
    miss = miss_table(flights)
    moved_km = distance_km(before.lat, before.lon, flights.lat, flights.lon)
    # two reports can have the same time, and nothing can be divided by 0 seconds
    seconds = miss.seconds.where(miss.seconds > 0)
    speed_change = flights.speed_kt - before.speed_kt
    turn = (flights.direction_deg - before.direction_deg).abs()
    return pd.DataFrame({
        "gap_seconds": miss.seconds,
        "moved_km": moved_km,
        "miss_km": miss.km,
        "miss_km_per_second": miss.km / seconds,
        "needed_kmh": moved_km / seconds * 3600,
        "speed_change_kt": speed_change,
        "speed_change_kt_per_second": speed_change / seconds,
        # from 350 to 10 degrees is a turn of 20 and not of 340
        "direction_change_deg": np.minimum(turn, 360 - turn),
        # drift_km gives 0 after more than 2 minutes of silence, because then no pair lies inside its window
        "sum_of_misses_km": np.where(miss.seconds > LONGEST_GAP_SECONDS, np.nan, drift_km(flights)),
        "speed_kt": flights.speed_kt,
        "height_ft": flights.height_ft,
    })[miss.seconds.notna()]
