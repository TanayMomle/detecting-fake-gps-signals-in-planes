import numpy as np
import pandas as pd

from more_days import describe


def plane(icao, north_km):
    # a report every 10 seconds for 6 minutes and 30 seconds, so 40 reports. The last one is moved north by so many km
    lat = np.full(40, 28.5665)
    lat[-1] += north_km / 111.195
    return pd.DataFrame({
        "icao": icao, "type": "A320", "time": pd.Timestamp("2025-10-22") + pd.to_timedelta(np.arange(40) * 10, unit="s"),
        "lat": lat, "lon": 77.1031, "height_ft": 3000, "speed_kt": 0.0, "direction_deg": 90.0})


def test_describe():
    # 30 km in 10 seconds is a big jump, 19 km is too short for the rule
    reports = pd.concat([plane("800001", 30), plane("800002", 19)], ignore_index=True)
    assert describe("more/2025-10-22", reports) == {
        "day": "2025-10-22", "planes": 2, "reports": 80, "flights": 2, "caught_by_jump_rule": 1}
