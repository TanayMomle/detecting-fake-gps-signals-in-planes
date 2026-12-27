import pandas as pd

from one_plane import lines_of_plane

T = pd.Timestamp("2025-11-03 15:46:57")


def reports():
    """10 reports, 10 seconds apart. From the fifth one on the plane is 0.1 degrees further north"""
    plane = pd.DataFrame({"icao": "800001", "time": [T + pd.Timedelta(seconds=10 * i) for i in range(10)],
                          "lat": [28.0] * 4 + [28.1] * 6, "lon": 77.0, "height_ft": 3000,
                          "gps_height_ft": 2900, "speed_kt": 100.0})
    return pd.concat([plane.assign(icao="800000", lat=20.0), plane], ignore_index=True)


def test_needed_and_claimed_speed():
    # 0.1 x 111.195 = 11.12 km in 10 s is 4003 km/h. 100 knots are 185.2 km/h
    line = lines_of_plane(reports(), "800001", T + pd.Timedelta(seconds=40), T + pd.Timedelta(seconds=50)).iloc[3]
    assert (line.time_india, line.lat, line.claimed_kmh, line.needed_kmh) == ("21:17:37", 28.1, 185, 4003)
    assert (line.height_ft, line.gps_height_ft) == (3000, 2900)


def test_three_lines_around():
    lines = lines_of_plane(reports(), "800001", T + pd.Timedelta(seconds=40), T + pd.Timedelta(seconds=50))
    assert lines.time_india.tolist()[0] == "21:17:07" and len(lines) == 3 + 2 + 3
    # there is nothing before the first report
    assert len(lines_of_plane(reports(), "800001", T, T)) == 1 + 3
