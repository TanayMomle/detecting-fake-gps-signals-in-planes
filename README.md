# Detecting fake GPS signals in planes

Someone on the ground can send out a false GPS signal, and planes nearby then believe they are somewhere else. This project finds such planes in open flight data. Planes send their position, height, speed and direction every few seconds, and volunteers publish these messages.

The web page has a map that replays one hour near Delhi: https://tanaymomle.github.io/detecting-fake-gps-signals-in-planes/

<a href="https://tanaymomle.github.io/detecting-fake-gps-signals-in-planes/"><img src="docs/map.png" width="480" alt="Map of the area around Delhi airport. Dotted lines run from four places near the airport to one magenta diamond near Meerut"></a>

This is 2 November 2025 at 17:52:08 in India. Four planes claim to be at nearly the same place near Meerut, 66 to 91 km from their last positions before the jump.

## Result of the fair test

I fixed the method and the [pass marks](pass_marks.md) first. Then the test ran one time on the closed days: 10 days from 2026 that I had not looked at, with 46,522 flights near six Indian airports.

| Pass mark | Practice days | Closed days | |
|---|---|---|---|
| 1. jumps from 5 km: at least 90 of 100 caught | 93.9 | 93.8 | passed |
| 2. drifts from 20 km: at least 90 of 100 caught | 97.9 | 97.0 | passed |
| 3. at most 2 wrong alarms in 1,000 normal flights | 0.86 | 1.34 | passed |
| 4. airport days marked as they should be: all | 78 of 78 | 51 of 60 | failed |
| 5. the closed days are used once | | one run | passed |

The jumps and drifts are made fakes in copies of normal flights. An airport is marked for a day when 3 or more planes near it get an alarm within one hour.

Mark 4 failed because many reports came in 30 to 45 seconds late, mostly near Hyderabad. The planes seemed to stand still and then jump ahead, and my checks took that for a wrong position. Mark 3 leaves out the flights of marked airport days. With all flights it is 12.21 wrong alarms in 1,000, far more than the mark allows.

## How the method works

Three checks compare each plane with its own reports from shortly before:

- The jump rule catches a plane that moves more than 20 km in less than 15 minutes, faster than 1,300 km/h.
- The miss check works out from speed and direction where the plane should be. After 10 seconds it may be 1.37 km away from there.
- The drift check adds up these misses for 2 minutes and allows 5.63 km.

A plane also sends a height from GPS. The checks never use it, so it is a second opinion. Near Delhi 290 planes had a wrong one from 30 October to 5 November 2025, and the checks caught 183 of them.

## The trained model

A trained model learns its own rule from examples. I tried one in place of the miss check. On the closed days it caught 58.8 of 100 jumps of 1 km, the three checks 25.9. I don't use it, because on the practice days it marked Mumbai once by mistake, and my rule from before the training asks for every mark.

## What it can't do

- It takes late reports for wrong positions.
- The GPS height shows no real event on the closed days, so the test doesn't show that the method finds a new one.
- It misses most jumps of 1 km.
- It can't judge a plane that shows up already fooled, for example after 15 minutes of silence. That was so for 61 of the 107 planes it missed near Delhi.
- It doesn't know who sent a signal or from where.

## How to run it

You need Windows, Python 3.14 and git. The commands are for PowerShell. The tests also run on Linux.

1. Get the code, install the packages and run the tests.

```
git clone https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes.git
cd detecting-fake-gps-signals-in-planes
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

2. Get the flight files, which are too big for git. They are in the release [Flight files](https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes/releases/tag/flight-files), 183 MB together.

```
curl.exe -LO https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes/releases/download/flight-files/days-2025.zip
curl.exe -LO https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes/releases/download/flight-files/fresh-days.zip
Expand-Archive days-2025.zip .
Expand-Archive fresh-days.zip fresh
```

You can also make a day yourself from the original archive. That downloads 3 to 4 GB, and nothing below needs it.

```
.venv\Scripts\python src/fetch.py 2025-11-02 data/check
```

3. Make the tables again, in this order, and then the web page `docs/index.html`.

```
.venv\Scripts\python src/coverage.py
.venv\Scripts\python src/jump_results.py
.venv\Scripts\python src/miss_results.py
.venv\Scripts\python src/fake_results.py
.venv\Scripts\python src/gps_height_results.py
.venv\Scripts\python src/more_days.py
.venv\Scripts\python src/model.py
.venv\Scripts\python src/model_results.py
.venv\Scripts\python src/judge.py
.venv\Scripts\python src/map_results.py
.venv\Scripts\python src/make_page.py
```

At the end `git status` shows no changed file, because the same numbers come out. All steps together took about 9 minutes on my laptop. `model.py` alone takes more than a minute and prints nothing until it is done.

[how-it-works.md](how-it-works.md#repeat-the-fair-test) says how to repeat the fair test.

## Which file does what

| Part | Files in `src/` |
|---|---|
| flight files | `fetch.py`, `load.py`, `coverage.py` |
| the three checks | `jump_rule.py`, `miss_check.py`, `drift_check.py`, `all_checks.py` |
| made fakes | `made_fakes.py`, `fake_results.py` |
| trained model | `features.py`, `model.py`, `model_results.py` |
| second opinion | `gps_height.py`, `two_opinions.py` |
| fair test | `judge.py`, `fair_test.py`, `after_the_test.py` |
| web page | `map_results.py`, `make_page.py`, `map_picture.py` |

[how-it-works.md](how-it-works.md) has every rule and [every file](how-it-works.md#every-file-in-src), [pass_marks.md](pass_marks.md) the rules of the fair test, and [DATA.md](DATA.md) the days and columns. `tests/` has a test for each rule.

## Data and licence

The code is under the [MIT licence](LICENSE). The flights come from the open archives of [adsb.lol](https://github.com/adsblol) and stay under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/), and so do the tables in `results/`. The towns in `towns.csv` come from [GeoNames](https://www.geonames.org), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
