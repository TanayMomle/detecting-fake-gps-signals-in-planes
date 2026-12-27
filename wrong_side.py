"""Finds out which of the two positions of a jump is the wrong one.

Normal planes use the same routes every day. So the place where fewer planes flew on normal days is the wrong one.
"""
import numpy as np
from sklearn.neighbors import BallTree

from distance import EARTH_RADIUS_KM

# the three days before the Delhi event, used only to learn where planes normally fly
ROUTE_DAYS = ["2025-10-27", "2025-10-28", "2025-10-29"]
CLOSE_KM = 5


class Routes:
    """answers how many different planes flew close to a place"""

    def __init__(self, reports):
        self.planes = reports.icao.factorize()[0]
        self.tree = BallTree(np.radians(reports[["lat", "lon"]].to_numpy()), metric="haversine")

    def planes_at(self, lat, lon):
        places = np.radians(np.column_stack([lat, lon]))
        return np.array([len(np.unique(self.planes[self.tree.query_radius([place], CLOSE_KM / EARTH_RADIUS_KM)[0]]))
                         for place in places], dtype=int)


def find_wrong_side(jumps, routes):
    """adds how many planes flew at both sides, and which side is wrong: 1, 2 or unknown"""
    first, second = routes.planes_at(jumps.lat_1, jumps.lon_1), routes.planes_at(jumps.lat_2, jumps.lon_2)
    wrong = np.where(first < second, "1", np.where(second < first, "2", "unknown"))
    return jumps.assign(planes_1=first, planes_2=second, wrong_side=wrong)


def wrong_reports(jumps):
    """the report on the wrong side of each jump, once, even when the plane jumps to it and away from it"""
    sides = []
    for side in ("1", "2"):
        columns = {f"{name}_{side}": name for name in ("time", "lat", "lon", "height_ft", "speed_kt", "direction_deg")}
        sides.append(jumps[jumps.wrong_side == side][["icao", "type", *columns]].rename(columns=columns))
    both = sides[0].merge(sides[1], how="outer")
    return both.drop_duplicates(["icao", "time", "lat", "lon"]).sort_values(["time", "icao"]).reset_index(drop=True)
