"""Finds the crowded places on the map, where many wrong positions lie close together."""
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

from distance import AIRPORTS, EARTH_RADIUS_KM, distance_km

CLOSE_KM = 5
FEWEST_POSITIONS = 10
ALONE = -1


def mark_crowded(positions):
    """adds the number of the crowded place to each position, or -1 when it lies alone"""
    dbscan = DBSCAN(eps=CLOSE_KM / EARTH_RADIUS_KM, min_samples=FEWEST_POSITIONS, metric="haversine", algorithm="ball_tree")
    return positions.assign(place=dbscan.fit_predict(np.radians(positions[["lat", "lon"]])))


def nearest_town(lat, lon, towns):
    """name of the nearest town and the distance to its middle"""
    km = distance_km(towns.lat, towns.lon, lat, lon)
    return towns.town[km.idxmin()], km.min()


def describe_places(marked, towns):
    """one row for each crowded place, the one with the most positions first"""
    rows = []
    for _, group in marked[marked.place != ALONE].groupby("place"):
        lat, lon = group.lat.mean(), group.lon.mean()
        town, town_km = nearest_town(lat, lon, towns)
        rows.append({
            "lat": round(lat, 4), "lon": round(lon, 4), "positions": len(group), "planes": group.icao.nunique(),
            "days": group.time.dt.date.nunique(), "km_from_delhi_airport": round(distance_km(lat, lon, *AIRPORTS["Delhi"]), 1),
            "nearest_town": town, "km_from_town": round(town_km, 1),
        })
    return pd.DataFrame(rows).sort_values("positions", ascending=False).reset_index(drop=True)
