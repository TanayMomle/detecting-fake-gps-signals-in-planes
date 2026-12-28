"""Writes the busiest hour near Delhi to results/, ready for the map on the web page.

    python src/map_results.py

It needs results/busiest_hour.csv from gps_height_results.py and results/crowded_places.csv from jump_results.py.
The tables hold no plane ids, because everything in them ends up on a public page.
"""
import pandas as pd

from all_checks import run_checks
from distance import AIRPORTS, distance_km
from jump_rule import NEAR_KM, find_jumps
from load import cut_into_flights
from map_data import OLDEST, km_east_north, mark_wrong, pictures
from miss_results import RESULTS, reports_of, save
from one_plane import INDIA
from real_fakes import planes_at
from wrong_side import ROUTE_DAYS, Routes, find_wrong_side


def near_delhi(reports):
    return reports[distance_km(reports.lat, reports.lon, *AIRPORTS["Delhi"]) <= NEAR_KM]


def caught_planes(reports, airport, start, end):
    """ids of the planes that got an alarm from one of the three checks in this time"""
    flights = cut_into_flights(reports)
    owner = flights.drop_duplicates("flight").set_index("flight")[["icao", "airport"]]
    alarms = run_checks(flights)["together"].join(owner, on="flight")
    return set(alarms.icao[(alarms.airport == airport) & alarms.time.between(start, end)])


def picture_table(drawn):
    """one row for each dot of the map. The last good place stands only next to wrong positions, the dotted line starts there"""
    east, north = km_east_north(drawn.lat, drawn.lon)
    good_east, good_north = km_east_north(drawn.good_lat, drawn.good_lon)
    return pd.DataFrame({
        "picture": drawn.picture, "time_india": (drawn.moment + INDIA).dt.strftime("%H:%M:%S"),
        "km_east": east.round(1), "km_north": north.round(1), "wrong": drawn.wrong,
        "good_km_east": good_east.round(1).where(drawn.wrong), "good_km_north": good_north.round(1).where(drawn.wrong)})


def map_facts(drawn, wrong_reports, caught, jumped, places):
    wrong = set(drawn.icao[drawn.wrong])
    return {
        "planes on the map": drawn.icao.nunique(),
        "planes caught by the three checks": len(caught),
        "caught planes with a wrong position on the map": len(caught & wrong),
        "caught planes without a wrong position on the map": len(caught - wrong),
        "caught planes without a big jump": len(caught - jumped),
        "other planes with a wrong position on the map": len(wrong - caught),
        "wrong positions": len(wrong_reports),
        "planes with a wrong position at the biggest crowded place": len(planes_at(wrong_reports, places.iloc[0])),
        "planes with a wrong position at the second crowded place": len(planes_at(wrong_reports, places.iloc[1])),
    }


def main():
    hour = pd.read_csv(RESULTS / "busiest_hour.csv", parse_dates=["start_utc", "end_utc"]).iloc[0]
    reports = reports_of(f"{hour.start_utc:%Y-%m-%d}")
    routes = Routes(pd.concat([reports_of(day)[["icao", "lat", "lon"]] for day in ROUTE_DAYS], ignore_index=True))
    jumps = find_wrong_side(find_jumps(reports), routes)
    marked = mark_wrong(reports, jumps)
    drawn = near_delhi(pictures(marked[marked.time.between(hour.start_utc - OLDEST, hour.end_utc)], hour.start_utc, hour.end_utc))
    wrong = near_delhi(marked[marked.wrong & marked.time.between(hour.start_utc, hour.end_utc)])
    jumped = set(jumps.icao[jumps.time_2.between(hour.start_utc, hour.end_utc)])
    caught = caught_planes(reports, hour.airport, hour.start_utc, hour.end_utc)
    if len(caught) != hour.planes_caught:
        raise SystemExit(f"The checks catch {len(caught)} planes, busiest_hour.csv says {hour.planes_caught}. Run python src/gps_height_results.py again.")

    save("map_facts", pd.DataFrame(map_facts(drawn, wrong, caught, jumped, pd.read_csv(RESULTS / "crowded_places.csv")).items(), columns=["fact", "value"]))
    picture_table(drawn).to_csv(RESULTS / "map_pictures.csv", index=False)
    east, north = km_east_north(wrong.lat, wrong.lon)
    positions = pd.DataFrame({"km_east": east.round(1), "km_north": north.round(1)}).sort_values(["km_east", "km_north"])
    positions.to_csv(RESULTS / "map_wrong_positions.csv", index=False)


if __name__ == "__main__":
    main()
