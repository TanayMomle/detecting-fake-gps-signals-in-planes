"""Draws how many made fakes each check catches, jumps on the left and drifts on the right."""
from matplotlib.figure import Figure

TEXT, GREY, GRID = "#191919", "#666666", "#e4e4e4"
# colours that colour-blind readers can tell apart. The markers differ too, because some lines lie on each other
CHECKS = {
    "jump_rule": ("rule for big jumps", "#257de0", "o"),
    "miss_check": ("miss check", "#f47230", "s"),
    "drift_check": ("drift check", "#00b894", "^"),
}


def draw(made):
    fig = Figure(figsize=(10, 4.7), dpi=150, layout="constrained", facecolor="white")
    fig.get_layout_engine().set(wspace=0.06)
    for axis, kind in zip(fig.subplots(1, 2, sharey=True), ("jump", "drift")):
        rows = made[made.kind == kind]
        for check, (name, colour, marker) in CHECKS.items():
            axis.plot(rows.size_km, rows[check], label=name, color=colour, marker=marker, markersize=7,
                      linewidth=2, markeredgecolor="white", clip_on=False, zorder=3)
        axis.set_title(f"{kind.capitalize()}s", color=TEXT, loc="left", fontsize=12)
        # the sizes go from 0.5 to 80 km, so equal steps on the axis are equal factors
        axis.set_xscale("log")
        axis.set_xticks(rows.size_km, [f"{size:g}" for size in rows.size_km])
        axis.minorticks_off()
        axis.set_xlabel("size of the fake in km", color=GREY)
        axis.set_ylim(0, 100)
        axis.grid(axis="y", color=GRID, linewidth=1)
        axis.tick_params(colors=GREY, length=0, pad=9)
        for side in axis.spines.values():
            side.set_visible(False)
    fig.axes[0].set_ylabel("caught of 100", color=GREY)
    fig.legend(*fig.axes[0].get_legend_handles_labels(), loc="outside upper left", ncols=3, frameon=False, labelcolor=TEXT)
    fig.supxlabel("Each fake ends with a jump back to the true position. A check that sees only this jump counts as well.", color=GREY, fontsize=9)
    return fig
