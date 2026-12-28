"""How big the miss is on a normal day, for short and long gaps between two reports."""
import pandas as pd

# seconds between two reports. 900 is the longest gap inside a flight, see load.py
GAPS = [0, 5, 15, 30, 60, 180, 900]


def by_gap(misses):
    """for each group of gaps: the pairs, the middle value and the value that 999 of 1,000 stay under"""
    group = pd.cut(misses.seconds, GAPS, labels=[f"{a}-{b}" for a, b in zip(GAPS, GAPS[1:])]).rename("gap_seconds")
    km = misses.km.groupby(group, observed=False)
    return pd.DataFrame({
        "pairs": km.size(), "middle_km": km.median(), "km_999_of_1000": km.quantile(0.999),
    }).round(3).reset_index()
