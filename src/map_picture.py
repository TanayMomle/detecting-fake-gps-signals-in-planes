"""Makes docs/map.png, the picture of the map at the top of the README.

    python src/map_picture.py

It draws one moment of the moving map with the code and the table of the web page. The browser Edge takes the picture without opening a window.
"""
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from page_map import moving_map

# 4 planes are wrong at this moment, and their lines come from four places. When 5 are wrong, the lines lie on each other
MOMENT = "17:52:08"
PICTURE = Path("docs/map.png")
WIDTH, HEIGHT = 480, 530
# Edge is on every Windows computer
BROWSER = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def one_moment(table, towns, moment):
    """the map at this moment, without the buttons and the slider, because nobody can press them in a picture"""
    chart = moving_map(table, towns)
    frame = chart.frames[table.picture[table.time_india == moment].iloc[0]]
    for place, layer in zip(frame.traces, frame.data):
        chart.data[place].update(x=layer.x, y=layer.y)
    chart.frames = []
    chart.layout.updatemenus = chart.layout.sliders = ()
    return chart.update_layout(width=WIDTH, height=HEIGHT, margin_b=48)


def main():
    if not BROWSER.exists():
        raise SystemExit(f"Edge isn't at {BROWSER}. Write the path of your Edge or Chrome into BROWSER in src/map_picture.py.")
    chart = one_moment(pd.read_csv("results/map_pictures.csv"), pd.read_csv("towns.csv"), MOMENT)
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "map.html"
        # without the margin of a normal page the map fills the picture
        page.write_text(chart.to_html(config={"displayModeBar": False}).replace("<body>", '<body style="margin:0">'), encoding="utf-8")
        # twice as many pixels as the README shows, so that the letters stay sharp. Drawn without the graphics card, every run gives the same file
        subprocess.run([BROWSER, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2", f"--window-size={WIDTH},{HEIGHT}",
                        "--virtual-time-budget=5000", f"--user-data-dir={folder}/browser", f"--screenshot={PICTURE.resolve()}", page.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print(f"{PICTURE} is written, the map at {MOMENT} Indian time")


if __name__ == "__main__":
    main()
