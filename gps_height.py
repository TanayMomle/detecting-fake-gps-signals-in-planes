"""Second opinion: compares the two heights that a plane sends, one from air pressure and one from GPS."""
import pandas as pd

# I picked this on the practice days. On the six quiet days nothing lies between 1,800 and 3,150 ft below.
# Planes send the difference only up to 3,150 ft, so a limit above that would miss most of them
TOO_LOW_FT = 3000
STEPS_FT = 500, 1000, 1500, 2000, 2500, 3000, 3500
BANDS_FT = {"below 10,000": (-2000, 10000), "10,000 to 20,000": (10000, 20000), "20,000 to 30,000": (20000, 30000),
            "30,000 and more": (30000, 100000)}


def height_difference(reports):
    """GPS height minus pressure height in feet, below zero when the GPS height is lower"""
    return reports.gps_height_ft - reports.height_ft


def wrong_heights(reports, limit=TOO_LOW_FT):
    """the reports with a GPS height that is too far below the pressure height"""
    return reports[height_difference(reports) <= -limit]


def normal_difference(reports):
    """how far apart the two heights are, for all reports and for four bands of pressure height"""
    rows = []
    for name, (low, high) in ({"all": (-2000, 100000)} | BANDS_FT).items():
        feet = height_difference(reports[(reports.height_ft >= low) & (reports.height_ft < high)]).dropna()
        rows.append({"pressure_height_ft": name, "reports": len(feet), "lowest": feet.min(),
                     "1_in_1000_is_below": feet.quantile(0.001), "middle": feet.median(),
                     "1_in_1000_is_above": feet.quantile(0.999), "highest": feet.max()})
    return pd.DataFrame(rows)


def count_steps(reports):
    """for several limits the reports and the planes that are at least so far below. A plane counts once a day"""
    rows = []
    for limit in STEPS_FT:
        low = wrong_heights(reports, limit)
        rows.append({"feet_below": limit, "reports": len(low), "planes": len(low.drop_duplicates(["day", "icao"]))})
    return pd.DataFrame(rows)
