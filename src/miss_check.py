"""The miss: how far a plane is from the place where its own speed and direction say it should be."""
import numpy as np
import pandas as pd

from claimed_speed import KNOTS_TO_KMH
from clock_error import is_clock_error
from distance import EARTH_RADIUS_KM

KM_PER_DEGREE = np.radians(EARTH_RADIUS_KM)
# first limit, chosen by hand. A plane can turn during a long silence, so longer gaps get more room
SHORT_GAP_SECONDS = 60
START_KM, SHORT_KM_PER_SECOND, LONG_KM_PER_SECOND = 0.3, 0.09, 0.15
# the final limit is the first limit times this number, found on 28 October 2025 by final_limit.py
FINAL_FACTOR = 1.14
# a very slow plane would turn a small miss into many seconds of flight
SLOWEST_KNOTS = 60


def miss_parts(flights):
    """for each report the seconds since the last report of its flight, and the east part and the north part of its miss

    Both parts are empty for the first report of a flight, without a speed or a direction, and after 0 seconds.
    """
    kmh, direction = flights.speed_kt * KNOTS_TO_KMH, np.radians(flights.direction_deg)
    now = pd.DataFrame({"flight": flights.flight, "lat": flights.lat, "lon": flights.lon,
                        "east": kmh * np.sin(direction), "north": kmh * np.cos(direction)})
    before = now.shift()
    seconds = flights.time.diff().dt.total_seconds().where(now.flight == before.flight)
    hours = (seconds / 3600).where(seconds > 0)
    # one degree of longitude gets shorter towards the poles
    moved_east = (now.lon - before.lon) * KM_PER_DEGREE * np.cos(np.radians((now.lat + before.lat) / 2))
    moved_north = (now.lat - before.lat) * KM_PER_DEGREE
    return pd.DataFrame({
        "seconds": seconds,
        "east_km": moved_east - (now.east + before.east) / 2 * hours,
        "north_km": moved_north - (now.north + before.north) / 2 * hours,
    })


def miss_table(flights):
    """one row for each report with its miss in km. The miss is empty where it can't be worked out

    along_seconds is the part of the miss on the plane's own path, in seconds of flight (minus: it is too far behind).
    across_km is the part to the side.
    """
    kmh, direction = flights.speed_kt * KNOTS_TO_KMH, np.radians(flights.direction_deg)
    miss = miss_parts(flights)
    along_km = miss.east_km * np.sin(direction) + miss.north_km * np.cos(direction)
    across_km = (miss.east_km * np.cos(direction) - miss.north_km * np.sin(direction)).abs()
    km_per_second = np.maximum(kmh, SLOWEST_KNOTS * KNOTS_TO_KMH) / 3600
    return flights[["icao", "flight", "airport", "time"]].assign(
        seconds=miss.seconds, km=np.hypot(miss.east_km, miss.north_km), along_seconds=along_km / km_per_second, across_km=across_km)


def find_misses(flights):
    """only the reports that have a miss"""
    misses = miss_table(flights)
    return misses[misses.km.notna()].reset_index(drop=True)


def limit_km(seconds):
    """the miss that is still normal after a gap of so many seconds"""
    short = START_KM + SHORT_KM_PER_SECOND * seconds
    return np.where(seconds <= SHORT_GAP_SECONDS, short, LONG_KM_PER_SECOND * seconds)


def over_limit(misses, factor=1):
    return misses[misses.km > factor * limit_km(misses.seconds)]


def alarms(misses):
    """misses over the final limit that a clock error can't explain"""
    over = over_limit(misses, FINAL_FACTOR)
    return over[~is_clock_error(over)]
