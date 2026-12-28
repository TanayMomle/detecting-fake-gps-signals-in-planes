"""Looks closer at the closed days after the fair test was done. It changes no result of the test.

Run it with: python src/after_the_test.py. It needs the closed days in fresh/ and the tables in results/fair_test/.
"""
from pathlib import Path

import joblib
import pandas as pd

from all_checks import run_checks
from clock_error import reports_by_second
from distance import AIRPORTS, nearest_airport
from gps_height import wrong_heights
from late_reports import on_its_path, path_table, stood_still_before
from load import cut_into_flights, read_reports
from mark_days import FEWEST_PLANES, MUST_BE_MARKED, busiest_hour
from miss_check import alarms, find_misses
from miss_results import RESULTS, save
from missed_planes import first_wrong
from model_results import AT_ONCE, PRACTICE_DAYS
from more_days import MORE_DAYS
from one_plane import INDIA

CLOSED_DAYS = Path("fresh")
FOLDER = RESULTS / "after_the_test"
# the second in India in which the most planes got an alarm from a late report, and what came in shortly before it
LATE_BATCH = pd.Timestamp("2026-11-18 20:02:44")
BEFORE, AFTER = pd.Timedelta(seconds=35), pd.Timedelta(seconds=2)


def describe_airport_day(reports, flights, misses, found):
    """what the caught planes of one airport day did. found has the alarms, flights only the flights of this airport"""
    caught = flights[flights.flight.isin(found.flight)].drop_duplicates("flight").set_index("flight")
    start, planes = busiest_hour(found.join(caught.icao, on="flight", how="inner"))
    paths = path_table(misses, caught.index)
    return {
        "planes": caught.icao.nunique(), "flights": len(caught), "busiest_hour_india": (start + INDIA).strftime("%Y-%m-%d %H:%M"),
        "planes_in_that_hour": planes, "flights_on_their_path": paths.stays_on_its_path.eq(True).sum(),
        "middle_seconds_off": round(paths.seconds_off.median(), 1), "middle_km_to_the_side": round(paths.km_to_the_side.median(), 2),
        "planes_with_a_wrong_gps_height": caught.icao[caught.icao.isin(wrong_heights(reports).icao)].nunique(),
    }


def flights_off_path(flights, misses, found):
    """one row for each caught flight with a miss to the side"""
    paths = path_table(misses, found.flight.unique())
    paths = paths[paths.stays_on_its_path.eq(False)].drop(columns="stays_on_its_path").round(1)
    facts = flights.drop_duplicates("flight").set_index("flight")[["airport", "icao", "type"]]
    first = (found.groupby("flight").time.min() + INDIA).dt.strftime("%Y-%m-%d %H:%M:%S").rename("first_alarm_india")
    return facts.join(first).join(paths, how="inner").join(stood_still_before(flights, found).rename("stood_still_before"))


def planes_with_wrong_height(reports, flights, found):
    """one row for each plane with a wrong GPS height: near which airport and how it began, and if the old way caught it"""
    caught = set(flights.icao[flights.flight.isin(found.flight)])
    wrong = wrong_heights(reports).drop_duplicates("icao").set_index("icao")
    airports = pd.Series(nearest_airport(wrong.lat, wrong.lon)[0], index=wrong.index)
    return [{"icao": icao, "type": wrong.type[icao], "airport": airports[icao]}
            | first_wrong(reports[reports.icao == icao]) | {"caught": icao in caught} for icao in wrong.index]


def late_flights(misses):
    """for each airport the flights with a report that is more than 30 seconds off on the plane's own path"""
    over = alarms(misses)
    return over[on_its_path(over)].groupby("airport").flight.nunique().reindex(list(AIRPORTS), fill_value=0).to_dict()


def look_at_day(file, airports):
    """the tables of one day. airports are the marked ones"""
    reports = read_reports(file)
    flights = cut_into_flights(reports)
    misses, found = find_misses(flights), run_checks(flights)["together"]
    at = {airport: flights[flights.airport == airport] for airport in airports}
    return {
        "marked_airport_days": [{"airport": airport} | describe_airport_day(reports, part, misses, found) for airport, part in at.items()],
        "flights_off_path": [row for part in at.values()
                             for row in flights_off_path(part, misses, found[found.flight.isin(part.flight)]).to_dict("records")],
        "wrong_gps_heights": planes_with_wrong_height(reports, flights, found),
        "late_flights": [late_flights(misses)],
    }


def join_tables(name, files, parts):
    """the rows of one table from these days, with the day in front"""
    return pd.DataFrame([{"day": file.stem} | row for file, part in zip(files, parts) for row in part[name]])


def main():
    closed = sorted(CLOSED_DAYS.glob("*.parquet"))
    if not closed:
        raise SystemExit("No day files in fresh/. Unzip fresh-days.zip into it first.")
    counts = pd.read_csv(RESULTS / "fair_test" / "marked_airport_days.csv").query("way == 'old_way'").set_index("day")[list(AIRPORTS)]
    marked = {day: row.index[row >= FEWEST_PLANES].tolist() for day, row in counts.iterrows()}
    # the Delhi days stand next to them, because there the signals were fake
    marked |= {day: ["Delhi"] for day in MUST_BE_MARKED}
    known = [Path("data") / f"{day}.parquet" for day in sorted([*PRACTICE_DAYS, *MORE_DAYS], key=lambda day: day[-10:])]
    files = [*known, *closed]
    parts = joblib.Parallel(n_jobs=AT_ONCE)(joblib.delayed(look_at_day)(file, marked.get(file.stem, [])) for file in files)

    FOLDER.mkdir(exist_ok=True)
    for name in ("marked_airport_days", "late_flights"):
        save(name, join_tables(name, files, parts), FOLDER)
    # the known days had their own closer look in gps_height_results.py
    for name in ("flights_off_path", "wrong_gps_heights"):
        save(name, join_tables(name, closed, parts[len(known):]).round(1), FOLDER)
    batch = read_reports(CLOSED_DAYS / f"{LATE_BATCH:%Y-%m-%d}.parquet")
    save("one_late_batch", reports_by_second(batch, LATE_BATCH - BEFORE, LATE_BATCH + AFTER), FOLDER)


if __name__ == "__main__":
    main()
