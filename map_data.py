"""Prepares the busiest hour near Delhi for the moving map on the web page."""
import numpy as np

from distance import AIRPORTS, EARTH_RADIUS_KM

KM_PER_DEGREE = EARTH_RADIUS_KM * np.pi / 180


def km_east_north(lat, lon, airport="Delhi"):
    """how far a place is to the east and to the north of an airport, on a flat map"""
    airport_lat, airport_lon = AIRPORTS[airport]
    # degrees of longitude get narrower to the north, so take the width in the middle between both places
    width = np.cos(np.radians((lat + airport_lat) / 2))
    return (lon - airport_lon) * width * KM_PER_DEGREE, (lat - airport_lat) * KM_PER_DEGREE
