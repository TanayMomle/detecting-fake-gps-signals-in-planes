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

### The drift check

In a slow drift each miss is small, but all of them point the same way. A normal plane misses a little in all directions. So the drift check adds up the misses of the last 2 minutes and gives an alarm when the sum is longer than 5.63 km. I set this limit on 28 October too.

### Test on made fakes

I put fakes into copies of normal flights from the four quiet days, 1,500 for each kind and each size. A fake takes 1 to 7 minutes and moves only the claimed position. In a jump the position moves at once, in a drift it moves away little by little.

![How many of 100 made fakes each check catches, for jumps and for drifts from 0.5 to 80 km](results/made_fakes.png)

At the end of a fake the position is true again at once. This way back is a jump that the checks can see, for a drift as well. So the table has a second number for each kind, which counts only the alarms before the way back. All numbers are for the three checks together, caught of 100.

| Size in km | Jumps | Jumps before the way back | Drifts | Drifts before the way back |
|---|---|---|---|---|
| 0.5 | 2.4 | 1.0 | 1.0 | 0.0 |
| 1 | 32.0 | 21.1 | 15.7 | 0.1 |
| 2 | 66.0 | 51.7 | 43.9 | 0.0 |
| 3 | 86.5 | 73.3 | 70.0 | 0.1 |
| 5 | 93.9 | 83.9 | 78.2 | 0.1 |
| 8 | 97.6 | 89.6 | 86.1 | 33.2 |
| 12 | 97.7 | 89.2 | 90.4 | 55.7 |
| 20 | 99.3 | 92.4 | 97.9 | 94.9 |
| 40 | 99.9 | 96.0 | 99.7 | 99.3 |
| 80 | 99.9 | 97.2 | 99.9 | 99.9 |

The three checks still miss most jumps of 1 km and less. While a drift is still going on they miss nearly all up to 5 km, two of three with 8 km and nearly half with 12 km.

### Wrong alarms and pass marks

On the four quiet days the jump rule gives 0 wrong alarms, the miss check 11 and the drift check 8. Together 16 of 18,542 flights get one, which is 0.86 in 1,000.

| Pass mark | Result | State |
|---|---|---|
| jumps from 5 km: at least 90 of 100 caught | 93.9 | reached on the practice days |
| drifts from 20 km: at least 90 of 100 caught | 97.9 | reached on the practice days |
| at most 2 wrong alarms in 1,000 normal flights | 0.86 | reached on the practice days |
| 3 or more planes within one hour on the 7 Delhi days, and nowhere else on the 13 days and 6 airports | 78 of 78 right | reached on the practice days |

Without the way back the jumps of 5 km would be at 83.9 and the drifts of 20 km at 94.9. Only the final test on the closed days can prove a mark.

### Test on real fakes

On the 7 days with jumps, planes claimed 144 times to be within 5 km of the biggest wrong place (one plane on one day counts once). On the other 6 days no plane was there.

| Check | Caught of 144 |
|---|---|
| rule for big jumps | 90 |
| miss check | 81 |
| drift check | 29 |
| all together | 103 |

The drift check adds nobody here. It doesn't judge a plane that was silent for more than 60 seconds, and 122 of the 144 were, right before they showed up near the wrong place. In the made fakes that happens in about 8 of 100. So real fakes are harder to catch than made ones.

All checks are blind when a plane is silent for more than 15 minutes before it shows up at the wrong place. The miss check also ignores a fake that moves a plane forward or back on its own path by up to 30 seconds of flight. That is 6.9 km at 450 knots.

### A trained model, tried and not used

A trained model is a program that learns its own rule from examples. I wanted to know if it finds more small fakes than the miss check. Before the first training I wrote into [pass_marks.md](pass_marks.md) when it may take the place of the miss check. I had seen a first trial of a model by then, and the file says so.

The model gets 11 numbers for each two reports in a row, for example the gap, the miss, the speed the plane would need and the sum of the misses of 2 minutes. It learned on four normal days (22, 23, 24 and 27 October 2025), where half of the flights got a made fake. It is the `HistGradientBoostingClassifier` of scikit-learn: 250 small decision trees, and each one corrects mistakes of the ones before. I train five of them with different random numbers and use the average of their answers. The limit comes from three other normal days (25, 26 and 28 October), where 6 of 13,502 flights get an alarm.

The old way is the three checks. In the new way the model takes the place of the miss check. Both ran on the same made fakes (caught of 100):

| Size in km | Jumps, old way | Jumps, new way | Drifts, old way | Drifts, new way |
|---|---|---|---|---|
| 0.5 | 2.4 | 11.8 | 1.0 | 3.5 |
| 1 | 32.0 | 58.9 | 15.7 | 31.7 |
| 2 | 66.0 | 81.9 | 43.9 | 57.1 |
| 3 | 86.5 | 88.1 | 70.0 | 69.5 |
| 5 | 93.9 | 94.3 | 78.2 | 80.9 |
| 8 | 97.6 | 98.6 | 86.1 | 90.3 |
| 12 | 97.7 | 98.9 | 90.4 | 94.5 |
| 20 | 99.3 | 99.8 | 97.9 | 99.2 |

| | Old way | New way |
|---|---|---|
| flights with a wrong alarm, of 18,542 | 16 (0.86 in 1,000) | 24 (1.29 in 1,000) |
| real planes caught, of 144 | 103 | 108 |
| airport days marked as they should be, of 78 | 78 | 77 |

The new way finds many more fakes of 1 and 2 km. But on 27 October three planes near Mumbai get an alarm within 57 minutes, two from the model and one from the drift check. That marks an airport day that may not be marked. My rule asks for every mark, so the old way stays.

The first run said the opposite. After more than 2 minutes of silence the code gave the model a 0 for the sum of the misses, and it should have been empty. With this mistake all conditions were met, and the model would have taken the place of the miss check. I decided that the corrected code counts, because it does what I had asked for before any result. The numbers of the first run are in [results/first_run](results/first_run).

So the decision hangs on very little. The two answers near Mumbai are 0.935 and 0.934 with a limit of 0.919. In the first run they were 0.928 and 0.929 with a limit of 0.938.

- Each of the five models alone gives between 9 and 18 wrong alarms. The average of all five gives 18, as many as the worst single one.
- The miss is by far the most useful of the 11 numbers. When I mix it up between the reports, 838 of 882 caught jumps of 1 km are lost. Miss per second costs 630 and the sum of the misses 249. Each of the other eight costs at most 75.
- The model only learned from fakes that move the position. Near Delhi the fake signals changed the claimed speed too, and there it is less sure. One plane had a miss of 4.08 km after 6 seconds while its speed fell from 1,139 to 97 knots. The miss check gives an alarm for that. The model says 0.88, which is under its limit.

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

With the 13 days from 27 October to 8 November in `data/` and 22 to 26 October in `data/more/`, these commands make the tables and the chart in `results/` again:

```
.venv\Scripts\python coverage.py
.venv\Scripts\python jump_results.py
.venv\Scripts\python miss_results.py
.venv\Scripts\python fake_results.py
.venv\Scripts\python more_days.py
.venv\Scripts\python model.py
.venv\Scripts\python model_results.py
```

`model.py` trains the five models in about 80 seconds and saves them in `data/`. They are not in git, because the same command always gives the same models.

## What comes next

1. A check from outside with the height that a plane gets from GPS. No rule and no model has used it.
2. One final test on 10 days from 2026 that stay closed until then. The old way gives the result there, and the model runs next to it as a comparison.

[pass_marks.md](pass_marks.md) says what counts as good enough. I wrote it before the first result. No mark is proved yet.

## Data

The flights come from the open daily archives of [adsb.lol](https://github.com/adsblol), under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The tables in `results/` are made from them and have the same licence. The towns in `towns.csv` come from [GeoNames](https://www.geonames.org), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [DATA.md](DATA.md) explains every column.
