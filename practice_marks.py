"""Compares the results of the practice days with pass marks 1, 2 and 3. Only the fair test can prove a mark."""
import pandas as pd

# the marks from pass_marks.md
JUMPS_FROM_KM, DRIFTS_FROM_KM, CAUGHT_OF_100 = 5, 20, 90
WRONG_IN_1000 = 2


def worst(made, kind, from_km):
    """each size counts alone, so the size with the fewest catches decides"""
    return made.together[(made.kind == kind) & (made.size_km >= from_km)].min()


def compare_with_marks(made, made_before_the_end, wrong_in_1000):
    jumps, drifts = worst(made, "jump", JUMPS_FROM_KM), worst(made, "drift", DRIFTS_FROM_KM)
    table = pd.DataFrame([
        [f"1. jumps from {JUMPS_FROM_KM} km, caught of 100", f"at least {CAUGHT_OF_100}", jumps,
         worst(made_before_the_end, "jump", JUMPS_FROM_KM), jumps >= CAUGHT_OF_100],
        [f"2. drifts from {DRIFTS_FROM_KM} km, caught of 100", f"at least {CAUGHT_OF_100}", drifts,
         worst(made_before_the_end, "drift", DRIFTS_FROM_KM), drifts >= CAUGHT_OF_100],
        ["3. wrong alarms in 1,000 normal flights", f"at most {WRONG_IN_1000}", wrong_in_1000, None, wrong_in_1000 <= WRONG_IN_1000],
    ], columns=["mark", "needed", "result", "without_the_way_back", "state"])
    return table.assign(state=table.state.map({True: "reached on the practice days", False: "not reached"}))
