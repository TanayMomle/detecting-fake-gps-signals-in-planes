"""Makes the web page docs/index.html from the files in results/.

    python src/make_page.py
"""
from pathlib import Path

import pandas as pd
from plotly.offline import get_plotlyjs_version

from page_charts import fake_sizes, jumps_by_day, late_batch, second_opinion
from page_look import STYLE
from page_map import moving_map, still_map
from page_numbers import all_numbers, read
from page_text import TITLE, whole_text

PAGE = Path("docs/index.html")


def drawing(name, chart):
    """the chart as a piece of a web page. Plotly writes the script in it"""
    return chart.to_html(full_html=False, include_plotlyjs=False, div_id=name, auto_play=False, config={"displayModeBar": False, "responsive": True})


def page():
    numbers, towns = all_numbers(), pd.read_csv("towns.csv")
    charts = {
        "moving": moving_map(read("map_pictures"), towns),
        "still": still_map(read("map_wrong_positions"), towns, read("crowded_places").head(2), [numbers["near_meerut"], numbers["near_airport"]]),
        "jumps": jumps_by_day(read("jump_days")),
        "sizes": fake_sizes(read("made_fakes")),
        "opinion": second_opinion(read("two_opinions")),
        "late": late_batch(read("after_the_test/one_late_batch")),
    }
    text = whole_text(numbers, read("fair_test/marks"), {name: drawing(name, chart) for name, chart in charts.items()})
    # the small version of Plotly has all charts used here, and its number has to fit the Python package
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<link rel="icon" href="data:,">
<style>{STYLE}</style>
<script src="https://cdn.plot.ly/plotly-basic-{get_plotlyjs_version()}.min.js"></script>
</head>
<body>
<main>
{text}
</main>
</body>
</html>
"""


def main():
    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(page(), encoding="utf-8", newline="\n")
    print(f"{PAGE} is written, {PAGE.stat().st_size / 1000:.0f} KB")


if __name__ == "__main__":
    main()
