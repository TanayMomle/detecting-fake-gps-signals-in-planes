# Pass marks

Pass marks say what counts as good enough. I set these on 27 December 2026. At that point the project had no detection code and no results.

A flight is caught when the project says its position is fake. A sudden jump is a fake that moves the position to a wrong place at once. A slow drift moves it away from the true path a little at a time.

## The marks

1. Sudden jumps of 5 km or more: at least 90 of 100 caught.
2. Slow drifts that reach 20 km or more: at least 90 of 100 caught.
3. Wrong alarms (normal flights that get caught): at most 2 in 1,000 normal flights.
4. An airport is marked for a day when 3 or more planes are caught within one hour. All 7 Delhi days, 30 October to 5 November 2025, must be marked. No other practice day may be marked at any of the 6 airports.
5. The 10 fresh days stay zipped until the fair test and are used once.

The airports are Delhi, Mumbai, Bengaluru, Hyderabad, Kolkata and Chennai. A day is one data file, which covers one UTC day (05:30 in the morning to 05:30 the next morning in India). For mark 4 that makes 13 days times 6 airports, so 78 airport days: 7 must be marked and 71 must stay unmarked.

If a mark is missed, it stays here as it is and I report the miss.

## Days looked at before these marks were set

| Days | Looked at before? | Used for |
|---|---|---|
| 27 October to 8 November 2025 (13 days) | yes | practice, choosing all settings |
| 10 March, 15 July and 20 October 2026 | yes | nothing, left out of the draw for fresh days |
| 22 February, 2 March, 26 April, 14 June, 6 August, 17 September, 22 September, 14 October, 7 November and 18 November 2026 (10 days) | only the number of rows and planes | the fair test |

The 10 fresh days were drawn at random from all 2026 days up to 30 November. Nobody has searched them for fake signals.

The practice days were seen before the marks were set, so passing on them proves less than passing on the fresh days.

## Data

The flights come from the open daily archives of [adsb.lol](https://github.com/adsblol), under the Open Database License 1.0.
