# Pass marks

Pass marks say what counts as good enough. I set them on 27 December 2026. At that point the project had no detection code and no results. The exact meanings below were added on 27 December 2026, also before any detection code. Three lines on made fakes (their time, their direction and their end) came later on the same day, after the jump rule and the miss check but before the first made fake. On 28 December 2026 I added five more days, the rule for a trained model and the exact meaning of mark 4, before any training in this project and before any count for mark 4. Later on the same day the rules of the fair test were set, before the closed days were opened and before its code existed. The numbers in the marks did not change. The result of the fair test is below, under "Result of the fair test".

## The marks

1. Sudden jumps of 5 km or more: at least 90 of 100 caught.
2. Slow drifts that reach 20 km or more: at least 90 of 100 caught.
3. Wrong alarms (normal flights that get an alarm): at most 2 in 1,000 normal flights.
4. An airport is marked for a day when 3 or more planes are caught within one hour. All 7 Delhi days, 30 October to 5 November 2025, must be marked. No other practice day may be marked at any of the 6 airports.
5. The 10 fresh days stay zipped until the fair test and are used once.

The airports are Delhi, Mumbai, Bengaluru, Hyderabad, Kolkata and Chennai. For mark 4 that makes 13 days times 6 airports, so 78 airport days: 7 must be marked and 71 must stay unmarked.

If a mark is missed, it stays here as it is and I report the miss.

## What the words mean

One day is one data file. It covers one UTC day (Universal Time), which is 05:30 in the morning to 05:30 the next morning in India.

A new flight starts when a plane is silent for more than 15 minutes. Flights with fewer than 30 reports or shorter than 5 minutes are dropped. A flight belongs to the airport nearest to its first report.

A sudden jump is a fake that moves the position to a wrong place at once. A slow drift moves it away from the true path a little at a time. The size of a drift is the distance it reaches.

A fake is caught when its flight gets an alarm.

For mark 4 a plane is caught when one of its flights gets an alarm, and it counts for the airport of that flight. Within one hour means that the first and the last of these alarms are at most 60 minutes apart. A plane counts once in an hour.

A normal flight, for mark 3, is every untouched flight at all 6 airports on the quiet days 29 October, 6 November, 7 November and 8 November 2025. In the fair test it is every untouched flight of an airport day that the old way doesn't mark.

In the fair test I give the wrong alarm rate two times: once without the marked airport days (this one decides the mark) and once with all airport days, so that a wrongly marked day can't hide wrong alarms.

## The made fakes

Nobody has written down which real flights got a fake signal. So I put fakes into normal flights, where the right answer is known.

- A made fake moves only the position. Speed, direction and height stay as they were.
- It starts at a random time, at least 30 seconds after the first report, takes 1 to 7 minutes and ends before the last report. At least 4 reports lie inside.
- It moves the plane in one random direction. In a jump every report inside is moved by the full size. In a drift the shift grows evenly from zero at the start to the full size at the end.
- After the end the position is true again at once, for a jump and for a drift. So a drift also ends with a jump back, and a check can see that.
- For training, half of the flights of the four training days (22, 23, 24 and 27 October 2025) get one fake each. Half of these fakes are jumps and half are drifts. The size is random between 0.3 and 80 km on a log scale (so 1 to 2 km comes as often as 10 to 20 km).
- For testing there are 1,500 fakes for each kind (jump and drift) and each size (0.5, 1, 2, 3, 5, 8, 12, 20, 40 and 80 km). They go into normal flights.
- Each size counts alone. Every jump size from 5 km up and every drift size from 20 km up has to reach 90 of 100.

This has a limit. A real fake can also change the speed and direction so that everything fits. Then the method can only see the jump into the fake and the jump out of it.

## When the trained model may stay

A trained model is a program that learns its own rule from examples. The old way is the jump rule, the miss check and the drift check together. The new way is the jump rule, the drift check and the model together. The new way replaces the old one only if all of this is true on the practice days:

- The new way reaches marks 1 to 4.
- It catches at least 10 more of 100 made jumps of 1 km than the old way, and also at least 10 more of 100 made jumps of 2 km. This counts whole fakes, with the way back.
- It loses at most 5 of the 144 real planes at the biggest wrong place. A plane is lost when the old way catches it and the new way doesn't. A plane that only the new way catches doesn't make up for a lost one.

If one of them is missed, the old way stays and I report the model as tried and not used.

I set the 10 and the 5 after a first trial of a model, so they prove less than numbers set without one. That trial isn't in this repo.

The model gets one limit. On 25, 26 and 28 October together 1 in 2,000 flights may get an alarm from it. I use three days because with one day the limit hangs on 2 flights, and in the first trial the number of wrong alarms then changed a lot with the random start. The three simple checks keep the limits they have.

## Both ways in the fair test

This was decided on 28 December 2026, before the closed days were opened. In the fair test the old way and the new way run on the same flights. The old way gives the official result for every mark. The model is shown next to it as a comparison and can't change that result.

The reason: on the practice days the new way misses mark 4, so by the rule above the old way stays (`results/model_decision.csv`). A first run with a mistake in the code had said the opposite (`results/first_run/model_decision.csv`).

## The rules of the fair test

These rules were set on 28 December 2026, before the 10 closed days were opened. From here on no limit, no check, no setting of the model and no pass mark changes.

1. The closed days are in `fresh-days.zip`. Its SHA-256 is `60e07364caa02354fd9f73900e2d127d0d3fe21dd8388829be1f797b4aaa040d`. A SHA-256 is a fingerprint of a file. If one byte of the file changes, the fingerprint is another one. Before the test I work it out again, and it has to be the same.
2. The old way (jump rule, miss check and drift check) is the official method. The new way with the trained model runs on the same flights and stands next to it.
3. The order is fixed. First I count what the data covers. Then the checks run on the untouched flights, and I find the marked airport days (3 or more planes caught within one hour). All flights of the other airport days are the normal flights. The old way decides which airport days are marked here, so both ways get the same normal flights.
4. Marks 1 and 2: 1,500 made fakes for each kind and each size go into normal flights, by the rules above, with the seed 2026 (the start number for the random choices). If a flight has no room for a fake, another one takes its place. The number with the way back to the true position decides. The number without it stands next to it.
5. Mark 3: the wrong alarms in 1,000 normal flights decide. The rate with all airport days stands next to it. I also show how many of the planes with an alarm had a wrong GPS height, because those alarms may be right. That number changes nothing in the mark.
6. Mark 4 needs a judge, because nobody knows the truth for the closed days. The judge is the GPS height, which the checks never use. An airport day has a real event when 3 or more planes went wrong near that airport. Mark 4 is reached only if every airport day with a real event is marked and no other one is. If there is no real event at all, no airport day may be marked.
7. A second number for real fakes, without a mark: of all planes with a wrong GPS height, how many does each way catch?
8. The program runs one time on the closed days. If it crashes, I fix only the crash and write that down here. A number that looks bad is no reason for a second run.

What the judge does, in detail:

- A GPS height is wrong when it is 3,000 ft or more below the pressure height (the height from air pressure). Every other GPS height is normal. Reports without one of the two heights are skipped.
- A plane went wrong when its GPS height was normal at most 15 minutes before it was wrong. It counts for the airport nearest to the report with the wrong height, and only once for that airport and day.
- A plane that arrives with a wrong GPS height doesn't count, because the fake signal reached it somewhere else.
- Pieces that are too short to be a flight count here too.

I picked the 3,000 ft on the practice days. The 3 planes are the same number as in mark 4.

## The frozen code

The code for the fair test is commit `b8e6ad04dbcb7570361f64af3ba59dc4ce4526a0` from 28 December 2026. With this commit all results were made again from the data files, and no file changed. Until the fair test is done only texts change after it.

The Python files were moved into the folder `src/` on 28 December 2026, after the test. The frozen commit `b8e6ad0` still has them in the old place, and there every command is without `src/`.

The trained model isn't in git. `python src/model.py` makes it again. The file `data/model.joblib` that I use has the SHA-256 `365abb2bcc172312b25bc16d03d0b2829e1501b50dec6de5167a84288467f7a5`, and a second training gave the same file.

Note from the test of the README on 28 December 2026: in a new clone the first training gave a file with another SHA-256, and the second training gave the one above again. The trees, the limits and all tables were the same both times. Chance decides in which form the file is written. So another SHA-256 alone doesn't mean another model.

## Result of the fair test

The 10 closed days were opened on 28 December 2026. Before that the code was compared with the frozen commit and was the same, both fingerprints were right and all 175 tests passed. The program ran one time and didn't crash. The tables are in `results/fair_test/`, and they were pushed (commit `f4dbae2`) before any detail was looked at.

The official result, from the old way:

| Mark | Needed | Practice days | Closed days | |
|---|---|---|---|---|
| 1. jumps from 5 km, caught of 100 | at least 90 | 93.87 | 93.80 | passed |
| 2. drifts from 20 km, caught of 100 | at least 90 | 97.87 | 97.00 | passed |
| 3. wrong alarms in 1,000 normal flights | at most 2 | 0.86 | 1.34 | passed |
| 4. airport days marked as they should be | all | 78 of 78 | 51 of 60 | failed |
| 5. the closed days are used once | one run | | one run | passed |

Mark 4 failed. The judge sees no real event on the 10 days, so no airport day should be marked. The old way marks 9: Hyderabad on 6 August, 17 September, 22 September, 14 October, 7 November and 18 November, Chennai on 6 August and 18 November, and Bengaluru on 18 November. On 18 November near Hyderabad it caught 49 planes within one hour.

Mark 3 has to be read together with this. The rule leaves out all flights of marked airport days, here 5,533 of 46,522. With all airport days 568 of 46,522 flights get an alarm, which is 12.21 in 1,000. If the judge is right about all 9 airport days, that is far more than the mark allows.

What held and what got worse, for the old way:

| | Practice days | Closed days |
|---|---|---|
| made jumps of 5 km caught, of 100 | 93.9 | 93.8 |
| the same without the way back | 83.9 | 83.7 |
| made drifts of 20 km caught, of 100 | 97.9 | 97.0 |
| the same without the way back | 94.9 | 94.5 |
| made jumps of 2 km caught, of 100 | 66.0 | 63.9 |
| made jumps of 1 km caught, of 100 | 32.0 | 25.9 |
| wrong alarms in 1,000 normal flights | 0.86 | 1.34 |
| airport days marked by mistake | 0 of 71 | 9 of 60 |

A share near 90 can be off by about 1.5 by chance, a share near 26 by about 2.2. So the made fakes from 5 km up held, and the jumps of 1 km got worse. The step from 0.86 to 1.34 wrong alarms (16 flights then, 55 now) is small enough to be chance. The airport days got much worse.

The old way and the new way (with the trained model) on the closed days:

| | Old way (official) | New way |
|---|---|---|
| made jumps of 1 km caught, of 100 | 25.9 | 58.8 |
| made jumps of 2 km caught, of 100 | 63.9 | 80.1 |
| made jumps of 5 km caught, of 100 (mark 1) | 93.8, passed | 94.5, passed |
| made drifts of 20 km caught, of 100 (mark 2) | 97.0, passed | 98.7, passed |
| wrong alarms in 1,000 normal flights (mark 3) | 1.34, passed | 1.81, passed |
| wrong alarms in 1,000 with all airport days | 12.21 | 13.37 |
| airport days right (mark 4) | 51 of 60, failed | 50 of 60, failed |
| planes with a wrong GPS height caught | 5 of 10 | 5 of 10 |

The new way did better on made fakes, most of all on small jumps. The old way did better on normal flights: 55 wrong alarms where the new way has 74, and one airport day less marked by mistake. Both miss mark 4. The old way stays the official method.

Real fakes: 10 planes had a wrong GPS height on the 10 days, and each way caught 5 of them. On the 7 Delhi days the old way caught 183 of 290 near Delhi (63 of 100). 10 planes are too few to compare that with.

### A closer look, done after the test

This part was written after the test and changes no result. The numbers come from `after_the_test.py` and are in `results/after_the_test/`.

The main cause of the 9 marked airport days is late time stamps. A position message has no time in it, the time is added on the ground ([ADS-B Exchange](https://streaming-docs.adsbexchange.com/guides/timestamps), another network, explains this for its own data). Near Hyderabad many reports came in late and in batches, and it looks as if they got the time of arrival. A plane then seems to stand still and to jump ahead on its own path. The miss check ignores up to 30 seconds of this. I chose the 30 after a batch on 29 October 2025 that was up to 14 seconds late. On the marked airport days the middle value lies between 31 and 44 seconds.

- 513 flights got an alarm on these airport days, and 459 of them never left their own path. Another 45 left it, but also seemed to stand still shortly before at least half of their alarms. That fits a late report in a turn. Five of these 45 were read line by line, the others only sorted by this rule. The other 9 have single causes: one real wrong GPS height, one turn during a gap, and seven with a few broken or old reports.
- On 18 November 1 report came in near Hyderabad from 20:02:11 to 20:02:43 in India. In the 2 seconds after that 28 came in, and 10 planes got an alarm at once. They were 33 to 40 seconds late. Around the other airports the reports went on.
- Flights with a report more than 30 seconds off on their own path: 17 on the 18 days I knew, at most 4 at one airport on one day. On the closed days it is 367, and 293 of them are from 18 November.
- Of the 396 caught planes 1 sent a wrong GPS height. On the seven Delhi days it was 183 of 249.

So mark 4 failed because my checks take a late report for a wrong position. My data can't show why the reports were late.

The judge sees no real event, only 10 single planes with a wrong GPS height. For two of them a fake signal is possible: 80152c near Bengaluru on 14 October and 885230 near Delhi in the night after 18 November. A short web search on 28 December 2026 found no report about fake GPS signals for these two dates or for Hyderabad in November 2026. The other dates were not searched.

What a next version needs:

- A way to tell a late report from a wrong position. Many planes near one airport that jump ahead in the same second are a sign of a late batch. The price is that a fake which moves a plane along its own path gets harder to see.
- A way to deal with turns and waiting circles during a gap. They were behind the wrong mark at Mumbai in the rehearsal.
- New closed days. These 10 are known now and can't be a fair test again.

None of this is built, and no other limit was tried on these days.

## Why these numbers

They come from a first trial on the practice days, done before this project. The trial isn't in this repo, so nobody can check it here.

- The trial caught about 95 of 100 at jumps of 5 km and at drifts of 20 km. The mark of 90 is a bit below that.
- It gave less than 1 wrong alarm in 1,000. The mark of 2 in 1,000 means about 9 alarms on a day with 4,700 flights. One person can check that many by hand.
- One plane alone can have a broken receiver. Three near the same airport within an hour point to something outside the planes. Quiet days in the trial had at most 2.
- The dates of the Delhi days also come from the trial. The project has to show them again from the data.

## Days looked at before these marks were set

| Days | Looked at before? | Used for |
|---|---|---|
| 22, 23 and 24 October 2025 | only with the jump rule, on 28 December 2026 | training only |
| 25 and 26 October 2025 | only with the jump rule, on 28 December 2026 | the limit of the model only |
| 27 October 2025 | yes | training only |
| 28 October 2025 | yes | setting limits only |
| 29 October, 6, 7 and 8 November 2025 | yes | normal flights and made fakes for testing |
| 27, 28 and 29 October 2025 | yes | in part 3 also to learn the normal routes, no limit was set with them |
| 30 October to 5 November 2025 | yes | the 7 Delhi days |
| 10 March, 15 July and 20 October 2026 | yes | nothing, left out of the draw for fresh days |
| 22 February, 2 March, 26 April, 14 June, 6 August, 17 September, 22 September, 14 October, 7 November and 18 November 2026 (10 days) | only the number of rows and planes. Opened on 28 December 2026 for the fair test | the fair test |

The 10 fresh days were drawn at random from all 2026 days up to 30 November. I had not looked at them before the fair test, apart from the number of rows and planes.

The sentence above was corrected on 28 December 2026, after the test. It had said that nobody had searched these days for fake signals, and I can't know that. No rule and no number changed. The first line of `fair_test.py` still says it, because that file is part of the frozen code.

On 28 December 2026 the rehearsal of the fair test ran on 22 to 26 October 2025. The old way missed mark 4 there (29 of 30 airport days, `results/rehearsal/marks.csv`). A small trial outside this repo had run the three checks on these five days before and had shown the same mistake. No limit, no rule and no mark was changed after it.

The practice days were seen before the marks were set, so passing on them proves less than passing on the fresh days.

## Data

The flights come from the open daily archives of [adsb.lol](https://github.com/adsblol), under the Open Database License 1.0.

Also on 28 December 2026, after the test, eleven sentences in this file got new words. They had said "I" where a program did the work or where I hadn't written the text myself. No rule and no number changed.
