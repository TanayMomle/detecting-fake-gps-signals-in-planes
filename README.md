# Detecting fake GPS signals in planes

Someone on the ground can send out a false GPS signal, and planes nearby then believe they are somewhere else. This project looks for such planes in open flight data. Every few seconds a plane sends its position, height, speed and direction. Volunteers receive these messages and publish them.

The first case is Delhi. In early November 2025 crews [reported wrong GPS data](https://ops.group/blog/delhi-gps-interference-new-pilot-reporting-procedure/) near the airport for about a week.

## What works so far

### The rule for big jumps

It takes two reports in a row from the same plane and catches the plane when it moved more than 20 km in less than 15 minutes and would need more than 1,300 km/h for that.

I ran it on 13 days (27 October to 8 November 2025) within 150 km of Delhi, Mumbai, Bengaluru, Hyderabad, Kolkata and Chennai. These are the different planes it caught near Delhi:

| Day | Planes caught |
|---|---|
| 27, 28 and 29 October | 0 |
| 30 October | 16 |
| 31 October | 15 |
| 1 November | 18 |
| 2 November | 52 |
| 3 November | 41 |
| 4 November | 39 |
| 5 November | 22 |
| 6, 7 and 8 November | 0 |

- Together these are 160 different planes. At the other five airports the rule caught one plane in 13 days, because of a single broken report.
- 131 of them claimed a position in the same area, 78 km from Delhi airport and 11 km from the middle of Meerut. On 27, 28 and 29 October no plane flew within 5 km of the middle of that area.
- Planes at very different heights claimed the same speed there at the same moment. So the speed came from the fake signal too.

The rule can't see a jump of 20 km or less.

### The miss check

It looks for smaller fakes. From the speed and direction that a plane sends I work out where it should be at the next report. The distance to the place where it claims to be is the miss. On a normal day the middle value is 13 metres for gaps up to 5 seconds. A miss of more than 1.37 km after 10 seconds gives an alarm.

- I chose the limit on 28 October. On four other days without big jumps (29 October, 6, 7 and 8 November) 11 of 18,542 flights got a wrong alarm. That is 0.59 in 1,000.
- On 29 October at 08:50 Indian time 28 planes near Delhi, Mumbai and Hyderabad looked wrong together. Reports from these cities had almost stopped for 12 seconds. Then 48 came in within one second and got a time stamp that was up to 14 seconds late. The check now ignores a miss that a wrong time stamp can explain.

### Test on real fakes

On the 7 days with jumps, planes claimed 144 times to be within 5 km of the biggest wrong place (one plane on one day counts once). On the other 6 days no plane was there.

| Check | Caught of 144 |
|---|---|
| rule for big jumps | 90 |
| miss check | 81 |
| both together | 103 |

Both checks are blind when a plane is silent for more than 15 minutes before it shows up at the wrong place. They can't see a slow drift either. The miss check also ignores a fake that moves a plane forward or back on its own path by up to 30 seconds of flight. That is 6.9 km at 450 knots.

## How to run it

You need Python 3.14. The commands are for PowerShell on Windows.

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

The flight files are too big for git. This command makes one day file from the original archive. It downloads 3 to 4 GB and deletes the download at the end.

```
.venv\Scripts\python fetch.py 2025-11-02 data
```

With all 13 days in `data/`, these commands make the tables in `results/` again:

```
.venv\Scripts\python coverage.py
.venv\Scripts\python jump_results.py
.venv\Scripts\python miss_results.py
```

## What comes next

1. Made fakes: I move the positions of normal flights by a known amount and count how many get caught.
2. A check for slow drifts.
3. A trained model, which stays only if it beats the simple rules.
4. One final test on 10 days from 2026 that stay closed until then.

[pass_marks.md](pass_marks.md) says what counts as good enough. I wrote it before the first result. No mark is proved yet.

## Data

The flights come from the open daily archives of [adsb.lol](https://github.com/adsblol), under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The tables in `results/` are made from them and have the same licence. The towns in `towns.csv` come from [GeoNames](https://www.geonames.org), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [DATA.md](DATA.md) explains every column.
