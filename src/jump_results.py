"""Runs the jump rule on the 13 practice days and writes everything about the big jumps to results/.

    python src/jump_results.py
"""
from pathlib import Path

import pandas as pd

from claimed_speed import KNOTS_TO_KMH, both_sides, by_height, same_moment, share_round
from crowded_places import ALONE, describe_places, mark_crowded
from distance import AIRPORTS, distance_km
from jump_rule import NEAR_KM, count_planes, find_jumps, near
from load import read_reports
from one_plane import INDIA, lines_of_plane
from wrong_side import ROUTE_DAYS, Routes, find_wrong_side, wrong_reports

RESULTS = Path("results")
# picked by hand, because both the jump away and the jump back are in the data and few reports lie in between
EXAMPLE_DAY, EXAMPLE_PLANE = "2025-11-03", "801657"
# with so few planes on both sides the count decides little
FEW_PLANES = 20


def near_delhi(positions):
    return positions[distance_km(positions.lat, positions.lon, *AIRPORTS["Delhi"]) <= NEAR_KM]


def india(time):
    return (time + INDIA).strftime("%Y-%m-%d %H:%M:%S")


def jump_table(jumps):
    """the jumps with rounded numbers and Indian time"""
    needed = jumps.km / jumps.seconds * 3600
    table = jumps.assign(km=jumps.km.round(1), needed_kmh=needed.round(),
                         time_1=(jumps.time_1 + INDIA).dt.strftime("%Y-%m-%d %H:%M:%S"),
                         time_2=(jumps.time_2 + INDIA).dt.strftime("%Y-%m-%d %H:%M:%S"))
    return table.rename(columns={"time_1": "time_1_india", "time_2": "time_2_india"})


def main():
    files = sorted(Path("data").glob("*.parquet"))
    missing = set(ROUTE_DAYS) - {file.stem for file in files}
    if missing:
        raise SystemExit(f"data/ has no file for {', '.join(sorted(missing))}. Make it with python src/fetch.py.")
    days, jumps, route_reports, example = [], [], [], None
    for file in files:
        reports = read_reports(file)
        found = find_jumps(reports).assign(day=file.stem)
        days.append({"day": file.stem} | count_planes(found))
        jumps.append(found)
        if file.stem in ROUTE_DAYS:
            route_reports.append(reports[["icao", "lat", "lon"]])
        if file.stem == EXAMPLE_DAY:
            example = reports
    days = pd.DataFrame(days)
    routes = Routes(pd.concat(route_reports, ignore_index=True))
    jumps = find_wrong_side(pd.concat([j for j in jumps if len(j)], ignore_index=True), routes)
    delhi = jumps[near(jumps, "Delhi")]

    towns = pd.read_csv("towns.csv")
    wrong = mark_crowded(near_delhi(wrong_reports(jumps)))
    places = describe_places(wrong, towns)
    places["planes_on_27_28_29_october"] = routes.planes_at(places.lat, places.lon)
    meerut = towns[towns.town == "Meerut"].iloc[0]

    speeds = near_delhi(both_sides(jumps))
    pairs = same_moment(speeds)
    stay = jumps[(jumps.day == EXAMPLE_DAY) & (jumps.icao == EXAMPLE_PLANE)]

    facts = {
        "jumps": len(jumps),
        "planes caught": jumps.icao.nunique(),
        "jumps near Delhi": len(delhi),
        "planes caught near Delhi": delhi.icao.nunique(),
        "first jump near Delhi, Indian time": india(delhi.time_2.min()),
        "last jump near Delhi, Indian time": india(delhi.time_2.max()),
        "jumps near Delhi to the wrong side": (delhi.wrong_side == "2").sum(),
        "jumps near Delhi back to the right side": (delhi.wrong_side == "1").sum(),
        "jumps near Delhi with unknown wrong side": (delhi.wrong_side == "unknown").sum(),
        f"jumps near Delhi with at most {FEW_PLANES} planes on both sides": (delhi[["planes_1", "planes_2"]].max(axis=1) <= FEW_PLANES).sum(),
        "wrong positions near Delhi": len(wrong),
        "planes with a wrong position near Delhi": wrong.icao.nunique(),
        "wrong positions outside the crowded places": (wrong.place == ALONE).sum(),
        "km from the biggest crowded place to Meerut": round(distance_km(places.lat[0], places.lon[0], meerut.lat, meerut.lon), 1),
        "median claimed speed on the wrong side, knots": speeds.speed_wrong.median(),
        "median claimed speed on the right side, knots": speeds.speed_right.median(),
        "share of wrong side speeds that are a multiple of 10 m/s": round(share_round(speeds.speed_wrong), 3),
        "share of right side speeds that are a multiple of 10 m/s": round(share_round(speeds.speed_right), 3),
        "pairs of planes in a wrong place within 10 seconds": len(pairs),
        "median km between their wrong positions": round(pairs.km.median(), 3),
        "median difference of their wrong side speeds, knots": round((pairs.speed_wrong_a - pairs.speed_wrong_b).abs().median(), 1),
        "median difference of their right side speeds, knots": round((pairs.speed_right_a - pairs.speed_right_b).abs().median(), 1),
        "median difference of their heights, ft": (pairs.height_ft_a - pairs.height_ft_b).abs().median(),
    }

    RESULTS.mkdir(exist_ok=True)
    for name, table in {
        "jump_days": days,
        "jumps": jump_table(jumps),
        "crowded_places": places,
        "claimed_speeds": by_height(speeds),
        "same_moment": pairs,
        "one_plane": lines_of_plane(example, EXAMPLE_PLANE, stay.time_2.min(), stay.time_1.max()),
        "jump_facts": pd.DataFrame(facts.items(), columns=["fact", "value"]),
    }.items():
        table.to_csv(RESULTS / f"{name}.csv", index=False)
        print(f"{name}.csv, {len(table)} rows")
    print("\nDifferent planes caught\n" + days.to_string(index=False))
    print("\n" + places.to_string(index=False) + "\n")
    print("\n".join(f"{fact}: {value}" for fact, value in facts.items()))


if __name__ == "__main__":
    main()
