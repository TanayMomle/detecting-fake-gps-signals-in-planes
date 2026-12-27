"""Compares the speed a plane claims on the wrong side of a jump with the speed it claims on the right side."""
import numpy as np
import pandas as pd

from distance import distance_km

KNOTS_TO_KMH = 1.852
HEIGHTS = {"under 5,000 ft": 0, "5,000 to 10,000 ft": 5000, "10,000 ft and more": 10000}
# in 10 seconds a plane at 100 knots moves only 0.5 km, so both planes should still get the same signal
SAME_MOMENT = pd.Timedelta(seconds=10)
# claimed speeds come in whole knots for north and for east, so half a metre per second is the smallest useful step
ROUND_STEP, ROUND_ERROR = 10, 0.5


def both_sides(jumps):
    """one row for each jump: the claimed speed on the wrong side and on the right side"""
    known = jumps[jumps.wrong_side != "unknown"]
    first = known.wrong_side == "1"

    def wrong(name):
        return known[f"{name}_1"].where(first, known[f"{name}_2"])

    return pd.DataFrame({
        "day": known.day, "icao": known.icao, "time": wrong("time"), "lat": wrong("lat"), "lon": wrong("lon"),
        "height_ft": wrong("height_ft"), "direction_wrong": wrong("direction_deg"), "speed_wrong": wrong("speed_kt"),
        "speed_right": known.speed_kt_2.where(first, known.speed_kt_1),
    }).reset_index(drop=True)


def by_height(speeds):
    """middle value (median) of the claimed speeds for each day and height, only jumps with both speeds"""
    speeds = speeds.dropna(subset=["speed_wrong", "speed_right", "height_ft"])
    height = pd.cut(speeds.height_ft, [*HEIGHTS.values(), np.inf], right=False, labels=list(HEIGHTS)).rename("height")
    return speeds.groupby(["day", height], observed=True).agg(
        jumps=("icao", "size"), speed_wrong=("speed_wrong", "median"), speed_right=("speed_right", "median"),
    ).round(1).reset_index()


def same_moment(speeds):
    """pairs of different planes that were in a wrong place within 10 seconds of each other"""
    speeds = speeds.drop_duplicates(["icao", "time"]).drop(columns="day")
    pairs = speeds.merge(speeds, how="cross", suffixes=("_a", "_b"))
    seconds = (pairs.time_b - pairs.time_a).abs()
    pairs = pairs[(pairs.icao_a < pairs.icao_b) & (seconds <= SAME_MOMENT)]
    km = distance_km(pairs.lat_a, pairs.lon_a, pairs.lat_b, pairs.lon_b).round(3)
    return pairs.assign(km=km).sort_values("time_a").reset_index(drop=True)


def share_round(speed_kt):
    """share of the speeds that are a multiple of 10 metres per second. By chance it would be 1 in 10"""
    metres = speed_kt.dropna() * KNOTS_TO_KMH / 3.6
    return ((metres - (metres / ROUND_STEP).round() * ROUND_STEP).abs() <= ROUND_ERROR).mean()
