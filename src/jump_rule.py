"""The simple rule for big jumps: a plane can't be 20 km away a few seconds later."""
import pandas as pd

from distance import AIRPORTS, distance_km

# a good GPS position is wrong by some metres, so 20 km can't be a small error
FARTHEST_KM = 20
# after a longer silence the plane may have been anywhere
LONGEST_GAP = pd.Timedelta(minutes=15)
# passenger planes cruise at about 900 km/h, a strong wind from behind adds 200 to 300
FASTEST_KMH = 1300
# the day files only hold reports this close to an airport, see DATA.md
NEAR_KM = 150


def find_jumps(reports):
    """every pair of reports in a row that no passenger plane can fly, with both sides of the jump"""
    before = reports.shift()
    km = distance_km(before.lat, before.lon, reports.lat, reports.lon)
    gap = reports.time.diff()
    # no division, so two reports with the same time work too
    too_fast = km * 3600 > FASTEST_KMH * gap.dt.total_seconds()
    caught = (reports.icao == before.icao) & (km > FARTHEST_KM) & (gap < LONGEST_GAP) & too_fast
    sides = ["time", "lat", "lon", "height_ft", "speed_kt", "direction_deg"]
    return pd.concat([
        reports.loc[caught, ["icao", "type"]],
        before.loc[caught, sides].add_suffix("_1"),
        reports.loc[caught, sides].add_suffix("_2"),
        pd.DataFrame({"km": km, "seconds": gap.dt.total_seconds()})[caught],
    ], axis=1).reset_index(drop=True)


def near(jumps, airport):
    """True for each jump that has at least one side near the airport"""
    place = AIRPORTS[airport]
    return ((distance_km(jumps.lat_1, jumps.lon_1, *place) <= NEAR_KM)
            | (distance_km(jumps.lat_2, jumps.lon_2, *place) <= NEAR_KM))


def count_planes(jumps):
    """different planes caught at each airport, and at all airports together"""
    counts = {airport: jumps[near(jumps, airport)].icao.nunique() for airport in AIRPORTS}
    return counts | {"all": jumps.icao.nunique()}
