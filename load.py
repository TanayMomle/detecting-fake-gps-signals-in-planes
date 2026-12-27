"""Opens one day file, makes real units and cuts the reports of each plane into flights."""
from pathlib import Path

import pandas as pd

from distance import nearest_airport

# the files hold whole numbers, see DATA.md
DIVIDE_BY = {"lat": 100000, "lon": 100000, "speed_kt": 10, "direction_deg": 10}
TIME_STEPS_PER_SECOND = 100

# these three rules are part of the pass marks, see pass_marks.md
SILENCE = pd.Timedelta(minutes=15)
FEWEST_REPORTS = 30
SHORTEST_FLIGHT = pd.Timedelta(minutes=5)


def read_reports(path):
    """all reports of one UTC day in real units"""
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"{path} is not there. Put the day file there or make it with fetch.py.")
    reports = pd.read_parquet(path).astype({"icao": str, "type": str})
    for column, divider in DIVIDE_BY.items():
        reports[column] = reports[column] / divider
    # whole milliseconds, so that a silence of exactly 15 minutes stays exact
    reports["time"] = pd.to_datetime(reports.time * (1000 // TIME_STEPS_PER_SECOND), unit="ms")
    # the archive puts a few older reports into each file
    day = pd.Timestamp(path.stem)
    return reports[(reports.time >= day) & (reports.time < day + pd.Timedelta(days=1))].reset_index(drop=True)


def cut_into_flights(reports):
    """adds the columns flight and airport, drops flights that are too short"""
    new_plane = reports.icao != reports.icao.shift()
    after_silence = reports.time.diff() > SILENCE
    reports = reports.assign(flight=(new_plane | after_silence).cumsum())
    times = reports.groupby("flight").time.agg(["size", "min", "max"])
    kept = times[(times["size"] >= FEWEST_REPORTS) & (times["max"] - times["min"] >= SHORTEST_FLIGHT)]
    reports = reports[reports.flight.isin(kept.index)]
    first = reports.drop_duplicates("flight").set_index("flight")
    airport = pd.Series(nearest_airport(first.lat, first.lon)[0], index=first.index)
    return reports.assign(airport=reports.flight.map(airport)).reset_index(drop=True)


def load(path):
    return cut_into_flights(read_reports(path))
