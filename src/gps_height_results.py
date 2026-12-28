"""Checks the official method with the GPS height on all 13 practice days and writes the results to results/.

    python src/gps_height_results.py

It needs results/crowded_places.csv, so run python src/jump_results.py first.
"""
import pandas as pd

from alarm_causes import add_causes, alarm_list, count_causes
from all_checks import run_checks
from day_chart import draw_days
from distance import AIRPORTS, nearest_airport
from fake_results import join_days
from gps_height import count_steps, normal_difference, wrong_heights
from jump_rule import find_jumps
from load import cut_into_flights
from mark_days import HOUR, busiest_hour
from miss_results import DELHI_DAYS, LIMIT_DAY, NORMAL_DAY, QUIET_DAYS, RESULTS, between, reports_of, save
from missed_planes import km_to_places, missed_facts, missed_table, near_places
from one_plane import INDIA, lines_of_plane
from two_opinions import count_opinions, four_groups, opinions

SIX_QUIET_DAYS = NORMAL_DAY, LIMIT_DAY, *QUIET_DAYS
# the day file with two wrong heights near Delhi although it is a quiet day
ODD_DAY = "2025-11-07"
# flights at Delhi airport were late between 6 and 8 November, in Indian time
LATE_DATES = "2025-11-06", "2025-11-07", "2025-11-08"


def look_at(day, places):
    """everything about one day file that the tables need"""
    reports = reports_of(day)
    flights = cut_into_flights(reports)
    alarms = run_checks(flights)["together"]
    planes = opinions(reports, flights, alarms)
    delhi = planes[planes.airport == "Delhi"]
    owner = flights.drop_duplicates("flight").set_index("flight")[["icao", "airport"]]
    alarms = alarms.join(owner, on="flight")
    seen = {
        "heights": reports[["icao", "height_ft", "gps_height_ft"]].assign(day=day),
        "counts": count_opinions(planes, AIRPORTS).assign(day=day),
        "delhi": delhi,
        "delhi_alarms": alarms.loc[alarms.airport == "Delhi", ["icao", "time"]],
        "delhi_reports": reports.loc[nearest_airport(reports.lat, reports.lon)[0] == "Delhi", ["icao", "time", "height_ft", "gps_height_ft"]],
    }
    if day in DELHI_DAYS:
        missed = delhi.icao[delhi.wrong_height & ~delhi.caught]
        others = {"caught_only": delhi.caught & ~delhi.wrong_height, "neither": ~delhi.caught & ~delhi.wrong_height}
        seen["missed"] = missed_table(reports, flights, set(missed), set(find_jumps(reports).icao), places).assign(day=day)
        for group, planes in others.items():
            seen[group] = km_to_places(reports[reports.icao.isin(delhi.icao[planes])], places)
    return seen


def count_dates(reports, alarms, dates):
    """for each date in Indian time the planes seen, caught and with a wrong GPS height"""
    rows = []
    for date in dates:
        end = pd.Timestamp(date) + pd.Timedelta(days=1)
        that_day = between(reports, date, end)
        rows.append({"date_in_india": date, "planes": that_day.icao.nunique(), "caught": between(alarms, date, end).icao.nunique(),
                     "wrong_height": wrong_heights(that_day).icao.nunique()})
    return pd.DataFrame(rows)


def hour_to_replay(alarms):
    start, planes = busiest_hour(alarms)
    return pd.DataFrame([{"airport": "Delhi", "start_utc": start, "end_utc": start + HOUR, "start_india": start + INDIA,
                          "end_india": start + INDIA + HOUR, "planes_caught": planes}])


def odd_planes():
    """all lines of the planes near Delhi with a wrong GPS height on the odd day"""
    reports = reports_of(ODD_DAY)
    icaos = wrong_heights(reports).icao.unique()
    return pd.concat([lines_of_plane(reports, icao, *reports.time[reports.icao == icao].agg(["min", "max"])).assign(icao=icao) for icao in icaos])


def wrong_alarms():
    quiet = join_days({day: cut_into_flights(reports_of(day)) for day in QUIET_DAYS})
    return add_causes(alarm_list(quiet, run_checks(quiet)), pd.read_csv("alarm_causes.csv"))


def main():
    places = pd.read_csv(RESULTS / "crowded_places.csv")
    days = {day: look_at(day, places) for day in sorted([*SIX_QUIET_DAYS, *DELHI_DAYS])}

    def together(what, some_days=tuple(days)):
        return pd.concat([days[day][what] for day in some_days], ignore_index=True)

    quiet = together("heights", SIX_QUIET_DAYS)
    save("height_normal", normal_difference(quiet))
    save("height_steps", count_steps(quiet).merge(count_steps(together("heights", DELHI_DAYS)), on="feet_below", suffixes=("_quiet_days", "_delhi_days")))
    counts = together("counts")
    save("two_opinions", counts[["day", "airport", "planes", "caught", "wrong_height"]])
    draw_days(counts[counts.airport == "Delhi"], DELHI_DAYS).savefig(RESULTS / "two_opinions.png")
    save("plane_by_plane", four_groups({day: days[day]["delhi"] for day in DELHI_DAYS}))
    missed = together("missed", DELHI_DAYS)
    save("missed_planes", missed[["day", *missed.columns.drop("day")]].round(1))
    save("missed_facts", pd.DataFrame(missed_facts(missed).items(), columns=["fact", "planes"]))
    groups = {"missed": missed.filter(like="km_to_place")} | {group: together(group, DELHI_DAYS) for group in ("caught_only", "neither")}
    save("near_places", pd.DataFrame({group: near_places(km) | {"all planes": len(km)} for group, km in groups.items()})
         .rename_axis("within_25_km_of").reset_index())
    save("late_flight_dates", count_dates(together("delhi_reports"), together("delhi_alarms"), LATE_DATES))
    save("odd_planes", odd_planes())
    save("busiest_hour", hour_to_replay(together("delhi_alarms")))
    causes = wrong_alarms()
    save("wrong_alarm_causes", causes)
    save("wrong_alarm_groups", count_causes(causes))


if __name__ == "__main__":
    main()
