# How it works

This is the long version of the [README](README.md): every rule, what came out of it, and what went wrong. The numbers come from the tables in `results/`. What counts as good enough is in [pass_marks.md](pass_marks.md), and [DATA.md](DATA.md) explains the flight files.

## The first case

The first case is Delhi. In early November 2025 crews [reported wrong GPS data](https://ops.group/blog/delhi-gps-interference-new-pilot-reporting-procedure/) near the airport for about a week.

## The rule for big jumps

It takes two reports in a row from the same plane and catches the plane when it moved more than 20 km in less than 15 minutes and would need more than 1,300 km/h for that.

It ran on 13 days (27 October to 8 November 2025) within 150 km of Delhi, Mumbai, Bengaluru, Hyderabad, Kolkata and Chennai. These are the different planes it caught near Delhi:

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

## The miss check

It looks for smaller fakes. From the speed and direction that a plane sends the check works out where it should be at the next report. The distance to the place where it claims to be is the miss. On a normal day the middle value is 13 metres for gaps up to 5 seconds. A miss of more than 1.37 km after 10 seconds gives an alarm.

- The limit comes from 28 October. On four other days without big jumps (29 October, 6, 7 and 8 November) 11 of 18,542 flights got a wrong alarm. That is 0.59 in 1,000.
- On 29 October at 08:50 Indian time 28 planes near Delhi, Mumbai and Hyderabad looked wrong together. Reports from these cities had almost stopped for 12 seconds. Then 48 came in within one second and got a time stamp that was up to 14 seconds late. The check now ignores a miss that a wrong time stamp can explain.

## The drift check

In a slow drift each miss is small, but all of them point the same way. A normal plane misses a little in all directions. So the drift check adds up the misses of the last 2 minutes and gives an alarm when the sum is longer than 5.63 km. This limit comes from 28 October too.

## Test on made fakes

A program puts fakes into copies of normal flights from the four quiet days, 1,500 for each kind and each size. A fake takes 1 to 7 minutes and moves only the claimed position. In a jump the position moves at once, in a drift it moves away little by little.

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

## Wrong alarms and pass marks

On the four quiet days the jump rule gives 0 wrong alarms, the miss check 11 and the drift check 8. Together 16 of 18,542 flights get one, which is 0.86 in 1,000.

| Pass mark | Result | State |
|---|---|---|
| jumps from 5 km: at least 90 of 100 caught | 93.9 | reached on the practice days |
| drifts from 20 km: at least 90 of 100 caught | 97.9 | reached on the practice days |
| at most 2 wrong alarms in 1,000 normal flights | 0.86 | reached on the practice days |
| 3 or more planes within one hour on the 7 Delhi days, and nowhere else on the 13 days and 6 airports | 78 of 78 right | reached on the practice days |

Without the way back the jumps of 5 km would be at 83.9 and the drifts of 20 km at 94.9. The limits come from practice days, so only the closed days could prove a mark.

## Test on real fakes

On the 7 days with jumps, planes claimed 144 times to be within 5 km of the biggest wrong place (one plane on one day counts once). On the other 6 days no plane was there.

| Check | Caught of 144 |
|---|---|
| rule for big jumps | 90 |
| miss check | 81 |
| drift check | 29 |
| all together | 103 |

The drift check adds nobody here. It doesn't judge a plane that was silent for more than 60 seconds, and 122 of the 144 were, right before they showed up near the wrong place. In the made fakes that happens in about 8 of 100. So real fakes are harder to catch than made ones.

All checks are blind when a plane is silent for more than 15 minutes before it shows up at the wrong place. The miss check also ignores a fake that moves a plane forward or back on its own path by up to 30 seconds of flight. That is 6.9 km at 450 knots.

## A second opinion from the GPS height

A plane sends two heights. One comes from the air pressure, the other from GPS. A fake signal can only change the second one, and the three checks use neither. So the two heights can tell me if a caught plane was really fooled.

On the six quiet days the GPS height lies between 475 ft below and 2,500 ft above the pressure height in 998 of 1,000 reports. I call it wrong when it is 3,000 ft or more below. I picked this limit on the practice days. Of 3.9 million reports on the quiet days 106 are so low, from 3 planes, and none lies between 1,800 and 3,150 ft below. A higher limit doesn't work, because [the scale for this difference](https://mode-s.org/1090mhz/content/ads-b/5-airborne-velocity.html) ends at 3,150 ft.

![Planes near Delhi on 13 days, caught by the three checks and with a wrong GPS height](results/two_opinions.png)

Both numbers go up on the same seven days and at the same airport. A plane counts once a day. It is caught when one of its flights gets an alarm, so pieces with fewer than 30 reports or under 5 minutes don't count here. In the table of the jump rule above they do.

| | Planes | Caught by the three checks | Wrong GPS height |
|---|---|---|---|
| Delhi, 30 October to 5 November | 4,150 | 249 | 290 |
| the other five airports on these days | 13,820 | 31 | 1 |
| all six airports on the six quiet days | 15,603 | 23 | 3 |

Plane by plane near Delhi on the seven days:

| | Wrong GPS height | No wrong GPS height |
|---|---|---|
| caught | 183 | 66 |
| not caught | 107 | 3,794 |

So the checks catch 183 of the 290 planes with a wrong GPS height, which is 63 of 100. For the other 66 caught planes the height proves nothing. 30 of them claimed to be within 25 km of one of the two wrong places far from the airport (78 and 79 km away). Of the 3,794 planes without any sign only 173 did.

What I know about the 107 planes that the checks missed:

- 61 had the wrong height right when they showed up. For 6 it was the first report of the day, and 55 had been silent for more than 15 minutes.
- 75 claimed to be within 25 km of one of the two far wrong places. With the third wrong place, in the city of Delhi, it is 100. But planes that land in Delhi normally come that close to it, so the 100 says little.
- 58 had the wrong height only in a piece that is too short to be a flight.

The checks compare a plane with its own reports from shortly before. A plane that first shows up in the wrong place has none. While it stays there, its position, speed and direction all come from the fake signal and fit each other. Only the pressure height is still true.

An idea for later is to use the GPS height as a fourth check. I haven't built it, because then it could no longer test the other three.

## What happened on 7 November

Hundreds of flights at Delhi airport were late that day, [more than 800](https://www.businesstoday.in/india/story/over-800-flights-delayed-at-delhi-airport-as-atc-system-glitch-cripples-operations-501329-2025-11-08) according to Business Today. My data shows no sign of fake GPS behind it. Of 616 planes near Delhi on that date in India none was caught and none had a wrong GPS height.

The government gives another reason. The system that passes flight plans to the air traffic controllers had a fault from [6 November](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2187630), and staff had to work through the plans by hand. It ran normally again on the [afternoon of 8 November](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2187933). That release speaks of delays and of cancellations of 46 flights. Neither release mentions GPS.

Two planes did have a wrong GPS height near Delhi in the night after, on 8 November at 01:55 and at 02:28. The data file of 7 November runs until 05:30 the next morning in India, so they count for that day. By the official blocks of plane ids (table 9-1 in [Annex 10 of the ICAO](https://antena.fe.uni-lj.si/literatura/Razno/Avionika/modes/annex10-vol3.pdf), the UN agency for flying) the first one is registered in Iran and the second one in Russia. Both had the wrong height in every report, from the first one on. My guess is that they got a fake signal somewhere on the way. My data starts 150 km from the airport, so it can't show that.

On 1 December 2025 the aviation minister [told parliament](https://www.newsonair.gov.in/civil-aviation-minister-informs-rajya-sabha-of-gps-spoofing-near-igi-airport-dgca-issues-sop) that some flights had reported fake GPS signals near Delhi airport while they used GPS to land on runway 10. The report names no dates, so it doesn't confirm my seven days one by one.

## The 16 wrong alarms, one by one

The lines around each of the 16 wrong alarms on the four quiet days show these causes:

| Cause | Alarms |
|---|---|
| turns and waiting circles that the plane really flew, with 21 to 335 seconds between two reports | 8 |
| wrong speed or direction in one to three reports, on a normal path | 6 |
| late time stamp, more than the 30 seconds that the miss check allows | 2 |
| one broken report | 0 |
| unknown | 0 |

15 of the 16 planes had a normal GPS height, and one sent none. Each alarm has its own line in [alarm_causes.csv](alarm_causes.csv).

## A trained model, tried and not used

A trained model is a program that learns its own rule from examples. I wanted to know if it finds more small fakes than the miss check. Before the first training [pass_marks.md](pass_marks.md) already said when it may take the place of the miss check. I had seen a first trial of a model by then, and the file says so.

The model gets 11 numbers for each two reports in a row, for example the gap, the miss, the speed the plane would need and the sum of the misses of 2 minutes. It learned on four normal days (22, 23, 24 and 27 October 2025), where half of the flights got a made fake. It is the `HistGradientBoostingClassifier` of scikit-learn: 250 small decision trees, and each one corrects mistakes of the ones before. Five of them are trained with different random numbers, and the average of their answers counts. The limit comes from three other normal days (25, 26 and 28 October), where 6 of 13,502 flights get an alarm.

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
- The miss is by far the most useful of the 11 numbers. When a program mixes it up between the reports, 838 of 882 caught jumps of 1 km are lost. Miss per second costs 630 and the sum of the misses 249. Each of the other eight costs at most 75.
- The model only learned from fakes that move the position. Near Delhi the fake signals changed the claimed speed too, and there it is less sure. One plane had a miss of 4.08 km after 6 seconds while its speed fell from 1,139 to 97 knots. The miss check gives an alarm for that. The model says 0.88, which is under its limit.

## A judge for the closed days

For the 10 closed days I didn't know which airports had fake signals. So the fair test needs a judge, and the judge is the GPS height. A plane went wrong when its GPS height was normal and then, at most 15 minutes later, 3,000 ft or more below the pressure height. Three such planes near one airport make a real event for that day. A plane that arrives with a wrong height doesn't count, because the fake signal reached it somewhere else.

The judge was tried on the 18 days I know, which are 108 airport days. It names the seven Delhi days and nothing else:

| Airport day | Planes that went wrong |
|---|---|
| Delhi, 30 October | 7 |
| Delhi, 31 October | 13 |
| Delhi, 1 November | 20 |
| Delhi, 2 November | 62 |
| Delhi, 3 November | 37 |
| Delhi, 4 November | 38 |
| Delhi, 5 November | 22 |
| Mumbai, 23 October | 2 |
| Mumbai, 27 October | 1 |

The judge has a weak spot. Each of the three planes at Mumbai sent one single broken GPS height between normal ones. A third broken report on 23 October would have made a real event out of nothing. The rule was written before this came up, so it stays as it is.

## The rehearsal of the fair test

`fair_test.py` does the whole fair test in one go. It first ran on 22 to 26 October 2025, as if these five days were closed. A small trial outside this repo had already shown me the wrong alarms and the mistake at Mumbai described below. The old way is the official method.

| Pass mark | Old way, practice days | Old way, rehearsal | New way, rehearsal |
|---|---|---|---|
| jumps from 5 km: at least 90 of 100 caught | 93.9 | 94.3 | 95.0 |
| drifts from 20 km: at least 90 of 100 caught | 97.9 | 97.9 | 99.3 |
| at most 2 wrong alarms in 1,000 normal flights | 0.86 | 1.26 | 1.32 |
| airport days marked as the judge says | 78 of 78 | 29 of 30 | 29 of 30 |

The old way misses the last mark. It marks Mumbai on 24 October, and the judge sees no plane going wrong there. Three planes got an alarm within one hour. Two of them flew waiting circles and sent nothing for 4 and 7 minutes. The third one turned between two reports that were 50 seconds apart.

The 1.26 leaves out Mumbai on 24 October, because the rule leaves out every marked airport day. With all airport days 32 of 21,113 flights get a wrong alarm, which is 1.52 in 1,000. On the four quiet days it was 0.86. So the method does worse on these normal days. The plane of one of the 32 flights also had a wrong GPS height, so that alarm may be right.

A wrongly marked Mumbai is the same kind of mistake that kept the model out. The decision about the model stays, because its rule was about the 13 practice days. In the rehearsal the new way makes this mistake too, on 25 October.

The numbers of the new way are too good here. The model was trained on 22, 23 and 24 October, and its limit comes from 25, 26 and 28 October.

## The fair test

The method and the pass marks were fixed first and then tested on 10 days from 2026 that I had not looked at before. The test ran one time, on 28 December 2026, with 46,522 flights near six Indian airports. One of the marks failed.

| Pass mark | Practice days | Closed days | |
|---|---|---|---|
| 1. jumps from 5 km: at least 90 of 100 caught | 93.9 | 93.8 | passed |
| 2. drifts from 20 km: at least 90 of 100 caught | 97.9 | 97.0 | passed |
| 3. at most 2 wrong alarms in 1,000 normal flights | 0.86 | 1.34 | passed |
| 4. airport days marked as they should be: all | 78 of 78 | 51 of 60 | failed |
| 5. the closed days are used once | | one run | passed |

The jumps and drifts are fakes that a program put into copies of normal flights. An airport is marked for a day when 3 or more planes near it get an alarm within one hour. On the closed days the GPS height of the planes says which airports had fake signals, and it says none. My method marked 9 airport days, 6 of them at Hyderabad.

Mark 3 leaves out the flights of marked airport days. With all flights it is 12.21 wrong alarms in 1,000, far more than the mark allows.

The cause was looked for after the test, and this changes no result. Many reports near Hyderabad came in about 30 to 45 seconds late, so the planes seemed to stand still and then to jump ahead. My checks take that for a wrong position. A next version has to tell the two apart, and it needs new closed days for its own test. All numbers are in [pass_marks.md](pass_marks.md).

## The model on the closed days

The model ran next to the three checks in the fair test, as a comparison:

| On the closed days | Old way (official) | New way |
|---|---|---|
| jumps of 1 km caught, of 100 | 25.9 | 58.8 |
| jumps of 2 km caught, of 100 | 63.9 | 80.1 |
| jumps of 5 km caught, of 100 | 93.8 | 94.5 |
| drifts of 20 km caught, of 100 | 97.0 | 98.7 |
| wrong alarms in 1,000 normal flights | 1.34 | 1.81 |
| airport days right | 51 of 60 | 50 of 60 |
| planes with a wrong GPS height caught | 5 of 10 | 5 of 10 |

It finds more small jumps again and gives more wrong alarms again. It misses mark 4 too.

## A closer look at the closed days

This came after the fair test, and it changes no result. These are the nine airport days that the old way marked:

| Airport day in 2026 | Planes caught | Most within one hour | Flights caught | Flights that stayed on their own path |
|---|---|---|---|---|
| Hyderabad, 6 August | 4 | 3 | 4 | 3 |
| Chennai, 6 August | 3 | 3 | 3 | 3 |
| Hyderabad, 17 September | 28 | 6 | 30 | 24 |
| Hyderabad, 22 September | 19 | 6 | 19 | 19 |
| Hyderabad, 14 October | 22 | 4 | 22 | 18 |
| Hyderabad, 7 November | 28 | 6 | 31 | 28 |
| Hyderabad, 18 November | 208 | 49 | 310 | 272 |
| Bengaluru, 18 November | 71 | 12 | 81 | 80 |
| Chennai, 18 November | 13 | 4 | 13 | 12 |

A flight that stays on its own path claims places where it really flies, at the wrong time. That fits a late time stamp. On the seven Delhi days 7 of 262 caught flights stayed on their path, here 459 of 513. The GPS height agrees: near Delhi 183 of 249 caught planes sent a wrong one, here 1 of 396.

On 18 November one batch is easy to see (`results/after_the_test/one_late_batch.csv`). From 20:02:11 to 20:02:43 in India 1 report came in near Hyderabad. In the next 2 seconds 28 came in, and 10 planes got an alarm at once. They were 33 to 40 seconds late. Around the other airports the reports went on. My data can't show why they were late.

10 planes had a wrong GPS height on the closed days, far too few near one airport for a real event. For two of them a fake signal is possible, one near Bengaluru on 14 October and one near Delhi in the night after 18 November. A short web search on 28 December 2026 found no report about fake signals for these two dates. The judge names no real event, so there was no event to look up.

## The web page

`make_page.py` writes `docs/index.html`, one page that shows the project. Python writes all of it with [Plotly](https://plotly.com/python/), a free library for charts.

Its moving map replays the hour in which the checks caught the most planes near Delhi: 2 November 2025 from 16:59 to 17:59 in India. A position on the map is wrong from a jump to the wrong side until the plane jumps back. When the data doesn't show which side was wrong, the plane isn't marked.

| In this hour | Planes |
|---|---|
| on the map | 100 |
| caught by the three checks | 33 |
| caught, with a wrong position on the map | 18 |
| caught, without a wrong position on the map | 15 |
| not caught, with a wrong position on the map | 2 |

13 of the 15 had no jump of more than 20 km, so only the miss check or the drift check saw them. For 1 plane the side is unknown, and 1 has only a jump back. The 2 planes in the last line sent too few reports in this hour to count as a flight. The numbers are in `results/map_facts.csv`.

The map knows only jumps of more than 20 km. As far as the data shows, one plane came back with a jump of 10.6 km. It stays marked for 77 more seconds, until it goes silent.

The map can also be too careful. In the picture in the README, which shows 17:52:08, four more planes are at the same place near Meerut, hidden under the magenta diamonds, and the map doesn't call them wrong. Three of them had been silent for 79 to 223 minutes before they showed up there. For the fourth the data doesn't show which side of the jump was wrong. All four had a wrong GPS height on that day.

## How to run every part

The [README](README.md#how-to-run-it) has the first steps: get the code, install the packages, unpack the flight files, make the tables and the page. All commands run from the main folder of the repo, in PowerShell on Windows.

What each step needs:

- `jump_results.py` has to run before `miss_results.py`, `fake_results.py`, `gps_height_results.py` and `model_results.py`, because they read its table of crowded places.
- `model.py` trains the five models in about 80 seconds and saves them in `data/`. They are not in git, because the same command gives the same models. The file can still differ in a few bytes. It is chance in which form it is written. The trees, the limits and the tables stay the same. `model.py` and `model_results.py` need about 3 GB of free memory each.
- `map_results.py` reads the day files and makes the tables for the map in about 10 seconds. `make_page.py` needs only the tables in `results/` and `towns.csv`.
- `fetch.py` makes one day file from the original archive. It deletes the download of 3 to 4 GB at the end. It takes a date of 2026 too, but so far it was only run for a day in 2025.

The closer look after the fair test needs all 28 day files, the 10 days of 2026 in the folder `fresh/`. It takes about 20 seconds:

```
.venv\Scripts\python src/after_the_test.py
```

The picture of the map in the README is made with the browser Edge:

```
.venv\Scripts\python src/map_picture.py
```

The rehearsal of the fair test takes about half a minute. The first folder has the day files, the second one gets the tables:

```
.venv\Scripts\python src/fair_test.py data/more data/rehearsal_again
git diff --no-index --stat results/rehearsal data/rehearsal_again
```

## Repeat the fair test

Everybody can run the fair test again and look if the same tables come out. This repeats the one run, with the same days and the same code. It is no second test, because the 10 days are known now.

You need `data/model.joblib` from `model.py` and the 10 day files in `fresh/`. This command takes about half a minute:

```
.venv\Scripts\python src/fair_test.py fresh data/fair_test_again
```

The tables go into a folder outside `results/`. With `results/fair_test` as the second folder the program stops, so nobody can write over the result by mistake. The folder is in `data/`, because git ignores everything in there.

Then compare the 8 new tables with the ones in the repo:

```
git diff --no-index --stat results/fair_test data/fair_test_again
```

When this prints nothing, all 8 tables are the same. Otherwise it names the files that differ. This was done in a new clone on 28 December 2026, with a model that was trained there, and all 8 tables were the same.

## Every file in src/

| File | What it does |
|---|---|
| `fetch.py`, `compare.py` | make one day file from the archive, compare two files of the same day |
| `load.py` | opens a day file, makes real units, cuts the reports of each plane into flights |
| `coverage.py` | counts planes, reports and flights for each day, airport and hour |
| `distance.py` | the six airports and the distance between two places |
| `fetch_towns.py` | makes `towns.csv` |
| `jump_rule.py`, `wrong_side.py` | find the big jumps and say which side of a jump is wrong |
| `crowded_places.py`, `claimed_speed.py`, `one_plane.py` | where the wrong positions lie, which speeds were claimed there, and one plane line by line |
| `miss_check.py`, `clock_error.py` | the miss check, and the misses that a wrong time stamp explains |
| `normal_miss.py`, `final_limit.py` | how big a miss normally is, and the limits that follow from it |
| `drift_check.py`, `all_checks.py` | the drift check, and all three checks on the same flights |
| `made_fakes.py`, `chart.py` | put fakes into copies of normal flights, and draw how many get caught |
| `wrong_alarms.py`, `real_fakes.py`, `practice_marks.py` | count wrong alarms and real fakes, compare with the pass marks |
| `jump_results.py`, `miss_results.py`, `fake_results.py` | run the checks on the 13 days and write the tables |
| `features.py`, `training_fakes.py`, `model.py` | the 11 numbers, the fakes for the training, and the training |
| `which_numbers.py`, `mark_days.py`, `keep_rule.py`, `model_results.py` | which numbers the model needs, the airport days, the rule for keeping the model, and the comparison |
| `more_days.py` | runs the jump rule on the five extra days |
| `gps_height.py`, `two_opinions.py`, `missed_planes.py`, `day_chart.py` | the GPS height, plane by plane, the missed planes, and the chart for each day |
| `alarm_causes.py`, `gps_height_results.py` | the 16 wrong alarms, and all tables with the GPS height |
| `judge.py`, `fair_test.py`, `fair_tables.py` | the judge, the fair test and its tables |
| `late_reports.py`, `after_the_test.py` | late reports, and the closer look after the fair test |
| `map_data.py`, `map_results.py` | the busiest hour, ready for the map |
| `page_look.py`, `page_map.py`, `page_charts.py`, `page_numbers.py`, `page_text.py`, `make_page.py` | the look, the maps, the charts, the numbers and the words of the web page, and the page itself |
| `map_picture.py` | the picture of the map in the README |

Every rule has a test in `tests/`: a small example where the right answer is known.

## What comes next

A next version has to notice when many reports arrive late together, because that is why mark 4 failed. It then needs new closed days for its test, and some of them should have a real event.
