"""Reads every number of the web page from the files in results/, so that none has to be typed by hand."""
from pathlib import Path

import pandas as pd

from mark_days import FEWEST_PLANES

RESULTS = Path("results")
# the two sizes of a jump that the text names: the first one is mostly missed, the second one is the size of mark 1
SMALL_KM, LARGE_KM = 1, 5


def read(name):
    return pd.read_csv(RESULTS / f"{name}.csv")


def in_words(day):
    """2025-11-02 as 2 November 2025"""
    day = pd.Timestamp(day)
    return f"{day.day} {day:%B %Y}"


def hour_numbers():
    hour, facts = read("busiest_hour").iloc[0], read("map_facts").set_index("fact").value
    return {
        "hour_day": in_words(hour.start_india), "hour_start": hour.start_india[11:16], "hour_end": hour.end_india[11:16],
        "caught": hour.planes_caught, "on_map": facts["planes on the map"],
        "wrong_on_map": facts["caught planes with a wrong position on the map"] + facts["other planes with a wrong position on the map"],
        "caught_and_wrong": facts["caught planes with a wrong position on the map"],
        "caught_not_wrong": facts["caught planes without a wrong position on the map"],
        "no_big_jump": facts["caught planes without a big jump"],
        "wrong_not_caught": facts["other planes with a wrong position on the map"],
        "near_meerut": facts["planes with a wrong position at the biggest crowded place"],
        "near_airport": facts["planes with a wrong position at the second crowded place"],
        "km_to_meerut": read("jump_facts").set_index("fact").value["km from the biggest crowded place to Meerut"],
    }


def practice_numbers():
    days, fakes, opinions = read("jump_days"), read("made_fakes"), read("two_opinions")
    with_jumps = days[days.Delhi > 0]
    jumps = fakes[fakes.kind == "jump"].set_index("size_km").together
    delhi = opinions[opinions.airport == "Delhi"]
    most = delhi.loc[delhi.caught.idxmax()]
    return {
        "practice_days": len(days), "first_jump_day": in_words(with_jumps.day.iloc[0]), "last_jump_day": in_words(with_jumps.day.iloc[-1]),
        "most_jumps": days.Delhi.max(), "most_jumps_elsewhere": days.drop(columns=["day", "Delhi", "all"]).max(axis=None),
        "fakes": fakes.fakes.iloc[0], "small_km": SMALL_KM, "large_km": LARGE_KM, "small_caught": jumps[SMALL_KM], "large_caught": jumps[LARGE_KM],
        "most_caught_day": in_words(most.day), "most_caught": most.caught, "wrong_height_that_day": most.wrong_height,
    }


def fair_numbers():
    marks, alarms, fakes = read("fair_test/marks"), read("fair_test/wrong_alarms"), read("fair_test/made_fakes")
    marked = read("fair_test/marked_airport_days").set_index(["way", "day"]).loc["old_way"]
    all_flights = alarms[(alarms.flights_of == "all airport days") & (alarms.check == "old_way")].iloc[0]
    small = fakes[(fakes.kind == "jump") & (fakes.size_km == SMALL_KM)].iloc[0]
    wrong_alarms, airport_days = marks.iloc[2], marks.iloc[3]
    return {
        "closed_days": len(marked), "closed_year": marked.index[0][:4], "closed_flights": all_flights.flights, "all_flights_rate": all_flights.per_1000,
        "marks": len(marks), "marks_passed": (marks.old_way_state == "passed").sum(), "marks_failed": (marks.old_way_state == "failed").sum(),
        "marked_airport_days": (marked >= FEWEST_PLANES).sum(axis=None),
        "real_events": (read("fair_test/judge").set_index("day") >= FEWEST_PLANES).sum(axis=None),
        "old_small": small.old_way, "new_small": small.new_way,
        "old_rate": wrong_alarms.old_way_fair, "new_rate": wrong_alarms.new_way_fair,
        "old_airport_days": airport_days.old_way_fair, "new_airport_days": airport_days.new_way_fair, "new_airport_days_practice": airport_days.new_way_practice,
    }


def late_numbers():
    """what happened near Hyderabad in one late batch, and on all airport days that were marked by mistake"""
    seconds, days = read("after_the_test/one_late_batch"), read("after_the_test/marked_airport_days")
    reports = seconds.Hyderabad
    burst = reports.idxmax()
    # the last second before the burst with more than a single report
    before = reports[:burst]
    quiet = seconds.loc[before[before > 1].index[-1] + 1:burst - 1]
    together = reports[burst:][(reports[burst:] > 0).cumprod().astype(bool)]
    # the table starts with the days near Delhi, where the signals were fake
    mistakes = days[days.airport != "Delhi"]
    return {
        "batch_day": in_words(quiet.second_india.iloc[0]), "quiet_from": quiet.second_india.iloc[0][11:], "quiet_seconds": len(quiet),
        "quiet_reports": quiet.Hyderabad.sum(), "burst_seconds": len(together), "burst_reports": together.sum(),
        "mistake_flights": mistakes.flights.sum(), "mistake_flights_on_path": mistakes.flights_on_their_path.sum(),
    }


def all_numbers():
    return hour_numbers() | practice_numbers() | fair_numbers() | late_numbers()
