"""Decides by the rule in pass_marks.md whether the model takes the place of the miss check."""
import pandas as pd

# written into pass_marks.md before the first training
MORE_OF_100 = 10
JUMP_SIZES_KM = 1, 2
MOST_LOST_PLANES = 5


def decide(marks, made, lost_planes):
    """one row for each condition and one for the decision

    marks is the comparison of the new way with the pass marks, made holds the made fakes of both ways, not rounded.
    """
    missed = marks[marks.state == "not reached"].mark.str.split(".").str[0]
    rows = [["the new way reaches marks 1 to 4", "all 4", len(marks) - len(missed), missed.empty]]
    for size in JUMP_SIZES_KM:
        jumps = made[(made.kind == "jump") & (made.size_km == size)].iloc[0]
        # rounded, because 163 and 13 of 1,500 are exactly 10 of 100 apart, but a computer gets 9.999999999999998
        more = round(jumps.new_way - jumps.old_way, 6)
        rows.append([f"more made jumps of {size} km caught of 100", f"at least {MORE_OF_100}", more, more >= MORE_OF_100])
    rows.append(["real planes lost of 144", f"at most {MOST_LOST_PLANES}", lost_planes, lost_planes <= MOST_LOST_PLANES])
    keep = all(row[-1] for row in rows)
    rows.append(["decision", "yes in every line", "the new way replaces the old one" if keep else "the old way stays", keep])
    table = pd.DataFrame(rows, columns=["condition", "needed", "result", "state"])
    return table.assign(state=table.state.map({True: "yes", False: "no"}))
