"""Looks at the planes with a wrong GPS height that got no alarm: where they came from and which place they claimed."""
import numpy as np
import pandas as pd

from distance import distance_km
from gps_height import height_difference, wrong_heights
from load import SILENCE
from one_plane import INDIA

# far enough for planes that circle around a wrong place. The second place is only 17.8 km from Delhi airport,
# so planes that land there normally come this close to it too
NEAR_PLACE_KM = 25


def km_to_places(reports, places):
    """for each plane the smallest distance to each crowded place"""
    km = pd.DataFrame({f"km_to_place_{n}": distance_km(reports.lat, reports.lon, place.lat, place.lon)
                       for n, place in enumerate(places.itertuples(), 1)})
    return km.groupby(reports.icao).min().round(1)


def first_wrong(plane):
    """how the first report with a wrong GPS height of one plane came, with the time since the report before it

    minutes_since_normal counts from its last report with a normal GPS height. Both are empty when there was none that day.
    """
    wrong = wrong_heights(plane)
    start = wrong.time.iloc[0]
    before = plane[plane.time < start]
    normal = before[height_difference(before).notna()]
    minute = pd.Timedelta(minutes=1)
    return {
        "first_wrong_india": (start + INDIA).strftime("%H:%M:%S"),
        "wrong_reports": len(wrong),
        "silent_minutes": (start - before.time.max()) / minute,
        "minutes_since_normal": (start - normal.time.max()) / minute,
    }


def missed_table(reports, flights, planes, jumped, places):
    """one row for each missed plane. planes are their ids, jumped are the ids the jump rule finds in all reports"""
    in_flights = set(wrong_heights(flights).icao)
    reports = reports[reports.icao.isin(planes)]
    rows = [{"icao": icao} | first_wrong(plane) | {"wrong_in_a_flight": icao in in_flights, "jump_in_a_short_piece": icao in jumped}
            for icao, plane in reports.groupby("icao")]
    return pd.DataFrame(rows).join(km_to_places(wrong_heights(reports), places), on="icao")


def near_places(km):
    """how many planes came within 25 km of each crowded place, of the first or the third, and of any of the three"""
    near = km <= NEAR_PLACE_KM
    return {"place 1": near.km_to_place_1.sum(), "place 2": near.km_to_place_2.sum(), "place 3": near.km_to_place_3.sum(),
            "place 1 or 3": (near.km_to_place_1 | near.km_to_place_3).sum(), "any place": near.any(axis=1).sum()}


def missed_facts(missed):
    """counts of the reasons. The first two and the last three groups each add up to all missed planes"""
    quarter = SILENCE / pd.Timedelta(minutes=1)
    # an empty value is a plane without an earlier report that day
    silent, normal = (missed[column].fillna(np.inf) for column in ("silent_minutes", "minutes_since_normal"))
    return {
        "missed planes": len(missed),
        "first report of the day was wrong": (silent == np.inf).sum(),
        "wrong right after more than 15 minutes of silence": ((silent > quarter) & (silent < np.inf)).sum(),
        "wrong with an earlier report in the last 15 minutes": (silent <= quarter).sum(),
        "no normal GPS height in the last 15 minutes": (normal > quarter).sum(),
        "last normal GPS height 1 to 15 minutes before": ((normal > 1) & (normal <= quarter)).sum(),
        "last normal GPS height at most 1 minute before": (normal <= 1).sum(),
        "wrong height only in pieces too short to be a flight": (~missed.wrong_in_a_flight).sum(),
        "the jump rule would find a jump in a short piece": missed.jump_in_a_short_piece.sum(),
    }
