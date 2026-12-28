"""Counts planes, reports and flights for each day, airport and hour.

    python src/coverage.py

It reads all day files in data/ and writes results/coverage_hours.csv and results/coverage_days.csv.
An hour without reports is marked "no data". It says nothing about the GPS in that hour.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from distance import AIRPORTS, nearest_airport
from load import cut_into_flights, read_reports


def count_hours(reports):
    """planes and reports for all 24 hours of the day at every airport"""
    airport = pd.Series(nearest_airport(reports.lat, reports.lon)[0], index=reports.index)
    counts = reports.groupby([airport, reports.time.dt.hour]).icao.agg(planes="nunique", reports="size")
    every_hour = pd.MultiIndex.from_product([AIRPORTS, range(24)], names=["airport", "hour_utc"])
    counts = counts.reindex(every_hour, fill_value=0)
    counts["state"] = np.where(counts.reports > 0, "data", "no data")
    return counts.reset_index()


def count_day(reports):
    """planes, reports and flights at every airport, and for all airports together"""
    airport = pd.Series(nearest_airport(reports.lat, reports.lon)[0], index=reports.index)
    flights = cut_into_flights(reports).drop_duplicates("flight").airport.value_counts()
    counts = reports.groupby(airport).icao.agg(planes="nunique", reports="size").reindex(list(AIRPORTS), fill_value=0)
    counts["flights"] = flights.reindex(counts.index, fill_value=0)
    # a plane that visits two airports counts once here, so this is less than the sum
    counts.loc["all"] = [reports.icao.nunique(), len(reports), flights.sum()]
    return counts.rename_axis("airport").reset_index()


def main():
    files = sorted(Path("data").glob("*.parquet"))
    if not files:
        raise SystemExit("No day files in data/. Make one with python src/fetch.py.")
    hours, days = [], []
    for file in files:
        reports = read_reports(file)
        hours.append(count_hours(reports).assign(day=file.stem))
        days.append(count_day(reports).assign(day=file.stem))
    hours, days = pd.concat(hours), pd.concat(days)
    Path("results").mkdir(exist_ok=True)
    hours[["day", "airport", "hour_utc", "planes", "reports", "state"]].to_csv("results/coverage_hours.csv", index=False)
    days[["day", "airport", "planes", "reports", "flights"]].to_csv("results/coverage_days.csv", index=False)

    everything = days[days.airport == "all"].set_index("day")
    print(pd.DataFrame({
        "reports": everything.reports, "planes": everything.planes, "flights": everything.flights,
        "planes near Delhi": days[days.airport == "Delhi"].set_index("day").planes,
        "hours without data": hours[hours.state == "no data"].groupby("day").size().reindex(everything.index, fill_value=0),
    }).to_string())
    print("\nFlights of each airport")
    print(days[days.airport != "all"].pivot(index="day", columns="airport", values="flights")[list(AIRPORTS)].to_string())


if __name__ == "__main__":
    main()
