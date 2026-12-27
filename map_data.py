"""Prepares the busiest hour near Delhi for the moving map on the web page."""
import numpy as np
import pandas as pd

from distance import AIRPORTS, EARTH_RADIUS_KM
from jump_rule import LONGEST_GAP

KM_PER_DEGREE = EARTH_RADIUS_KM * np.pi / 180
# 361 pictures for the hour, so at 10 in a second it plays in 36 seconds
EVERY = pd.Timedelta(seconds=10)
# a plane that has been silent for longer is no longer drawn. It would stand still on the map, and in a minute it flies up to 15 km
OLDEST = pd.Timedelta(seconds=60)


def km_east_north(lat, lon, airport="Delhi"):
    """how far a place is to the east and to the north of an airport, on a flat map"""
    airport_lat, airport_lon = AIRPORTS[airport]
    # degrees of longitude get narrower to the north, so take the width in the middle between both places
    width = np.cos(np.radians((lat + airport_lat) / 2))
    return (lon - airport_lon) * width * KM_PER_DEGREE, (lat - airport_lat) * KM_PER_DEGREE


def mark_wrong(reports, jumps):
    """adds wrong, True from a jump to the wrong side until the plane jumps back, and the last place before that made sense"""
    landing = jumps.rename(columns={"time_2": "time", "lat_2": "lat", "lon_2": "lon"})[["icao", "time", "lat", "lon", "wrong_side"]]
    reports = reports.merge(landing.drop_duplicates(), how="left", on=["icao", "time", "lat", "lon"])
    # after a long silence the jump rule can't see a jump back, so nobody knows if the plane is still wrong
    fresh_start = (reports.icao != reports.icao.shift()) | (reports.time.diff() >= LONGEST_GAP)
    # a jump back and a jump with an unknown side both end it
    wrong = (reports.wrong_side == "2").where(reports.wrong_side.notna() | fresh_start).ffill().astype(bool)
    return reports.assign(wrong=wrong, good_lat=reports.lat.where(~wrong).ffill(), good_lon=reports.lon.where(~wrong).ffill())


def last_reports(reports, moment):
    """the last report of each plane up to this moment, when it isn't too old"""
    past = reports[(reports.time <= moment) & (moment - reports.time <= OLDEST)]
    return past.drop_duplicates("icao", keep="last")


def pictures(reports, start, end):
    """one row for each plane in each picture"""
    moments = pd.date_range(start, end, freq=EVERY)
    return pd.concat([last_reports(reports, moment).assign(picture=number, moment=moment) for number, moment in enumerate(moments)],
                     ignore_index=True)
