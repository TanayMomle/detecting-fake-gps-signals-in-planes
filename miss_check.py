"""The miss: how far a plane is from the place where its own speed and direction say it should be."""
import numpy as np
import pandas as pd

from claimed_speed import KNOTS_TO_KMH
from distance import EARTH_RADIUS_KM

KM_PER_DEGREE = np.radians(EARTH_RADIUS_KM)
# first limit, chosen by hand. A plane can turn during a long silence, so longer gaps get more room
SHORT_GAP_SECONDS = 60
START_KM, SHORT_KM_PER_SECOND, LONG_KM_PER_SECOND = 0.3, 0.09, 0.15


def find_misses(flights):
    """one row for each two reports in a row of the same flight, with the miss of the later one in km"""
    kmh, direction = flights.speed_kt * KNOTS_TO_KMH, np.radians(flights.direction_deg)
    now = pd.DataFrame({"flight": flights.flight, "lat": flights.lat, "lon": flights.lon,
                        "east": kmh * np.sin(direction), "north": kmh * np.cos(direction)})
    before = now.shift()
    seconds = flights.time.diff().dt.total_seconds()
    hours = seconds / 3600
    # one degree of longitude gets shorter towards the poles
    moved_east = (now.lon - before.lon) * KM_PER_DEGREE * np.cos(np.radians((now.lat + before.lat) / 2))
    moved_north = (now.lat - before.lat) * KM_PER_DEGREE
    miss_east = moved_east - (now.east + before.east) / 2 * hours
    miss_north = moved_north - (now.north + before.north) / 2 * hours
    misses = flights[["icao", "flight", "airport", "time"]].assign(seconds=seconds, km=np.hypot(miss_east, miss_north))
    # without a speed or a direction the miss is empty
    return misses[(now.flight == before.flight) & (seconds > 0) & misses.km.notna()].reset_index(drop=True)


def limit_km(seconds):
    """the miss that is still normal after a gap of so many seconds"""
    short = START_KM + SHORT_KM_PER_SECOND * seconds
    return np.where(seconds <= SHORT_GAP_SECONDS, short, LONG_KM_PER_SECOND * seconds)


def over_limit(misses):
    return misses[misses.km > limit_km(misses.seconds)]
