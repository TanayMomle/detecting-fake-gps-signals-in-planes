"""Shows the reports of one plane line by line, with the speed it would need to get there."""
import pandas as pd

from claimed_speed import KNOTS_TO_KMH
from distance import distance_km

INDIA = pd.Timedelta(hours=5, minutes=30)
LINES_AROUND = 3


def lines_of_plane(reports, icao, first, last):
    """the reports from first to last, with 3 more before and after"""
    plane = reports[reports.icao == icao].reset_index(drop=True)
    before = plane.shift()
    seconds = plane.time.diff().dt.total_seconds()
    lines = pd.DataFrame({
        "time_india": (plane.time + INDIA).dt.strftime("%H:%M:%S"), "lat": plane.lat, "lon": plane.lon,
        "height_ft": plane.height_ft, "gps_height_ft": plane.gps_height_ft,
        "claimed_kmh": (plane.speed_kt * KNOTS_TO_KMH).round(),
        "needed_kmh": (distance_km(before.lat, before.lon, plane.lat, plane.lon) / seconds * 3600).round(),
        "seconds": seconds.round(2),
    })
    inside = plane.index[(plane.time >= first) & (plane.time <= last)]
    return lines.loc[max(inside[0] - LINES_AROUND, 0):inside[-1] + LINES_AROUND].reset_index(drop=True)
