"""The six airports and the distance between two places."""
import numpy as np

EARTH_RADIUS_KM = 6371
AIRPORTS = {
    "Delhi": (28.5665, 77.1031),
    "Mumbai": (19.09, 72.87),
    "Bengaluru": (13.2, 77.7),
    "Hyderabad": (17.24, 78.43),
    "Kolkata": (22.65, 88.45),
    "Chennai": (12.99, 80.17),
}


def distance_km(lat1, lon1, lat2, lon2):
    """haversine formula, takes degrees"""
    lat1, lon1, lat2, lon2 = (np.radians(x) for x in (lat1, lon1, lat2, lon2))
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(h))


def nearest_airport(lat, lon):
    """name of the nearest airport and the distance to it, for arrays of places"""
    lat, lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
    distances = np.array([distance_km(lat, lon, *place) for place in AIRPORTS.values()])
    return np.array(list(AIRPORTS))[distances.argmin(axis=0)], distances.min(axis=0)
