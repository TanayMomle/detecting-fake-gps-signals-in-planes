# About the flight files

The files in `data/`, `data/more/` and `fresh-days.zip` were cut from the open daily archives of adsb.lol, a group of volunteers who receive plane signals. The full archives are 3 to 4 GB a day, so they were made smaller first.

## Where they come from

- Practice days: https://github.com/adsblol/globe_history_2025
- Fresh days: https://github.com/adsblol/globe_history_2026
- Licence: [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). You may use and share the data. Name adsb.lol as the source, and share your cut-down copy under the same licence.

The tables in `results/` and `alarm_causes.csv` are made from the flight files and stay under the ODbL 1.0 too. The town names in `towns.csv` are under CC BY 4.0. The code has its own licence, MIT, in the file [LICENSE](LICENSE).

`PREFERRED_RELEASES.txt` in those repos has one line per day with the links of its parts (`.tar.aa` and `.tar.ab`). The parts joined in order make one tar file.

## Where to get them

Both files are in the release [Flight files](https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes/releases/tag/flight-files). SHA-256 is a fingerprint that shows if a file arrived unchanged. In PowerShell `Get-FileHash days-2025.zip` prints it.

| File | Unpack it into | Size | SHA-256 |
|---|---|---|---|
| `days-2025.zip` | the main folder. It makes `data/` and `data/more/` | 117 MB | `55f3f18e3b040f123dd1caffe4d8ecdf1a13574d7d73c32e2102a01400b337dd` |
| `fresh-days.zip` | a new folder `fresh/` | 66 MB | `60e07364caa02354fd9f73900e2d127d0d3fe21dd8388829be1f797b4aaa040d` |

## Which days

- `data/`: 27 October to 8 November 2025, 13 days in a row. These are the practice days. They were looked at before the pass marks were written, and all settings are chosen on them.
- `data/more/`: 22 to 26 October 2025, five days added on 28 December 2026. They come from the same archive and were made with the same rules. The jump rule catches nobody on them (`results/more_days.csv`). The rehearsal of the fair test ran on them too (`results/rehearsal/`).
- `fresh-days.zip`: 22 February, 2 March, 26 April, 14 June, 6 August, 17 September, 22 September, 14 October, 7 November and 18 November 2026. They were drawn at random from all 2026 days up to 30 November, leaving out 10 March, 15 July and 20 October, which had already been looked at. Before the fair test I had only counted their rows and planes and had not looked at them. They were opened on 28 December 2026 for the one run of the fair test (`results/fair_test/`). They are known now, so they can't be used for a second fair test.

What the normal days before the event are used for:

| Days | Use |
|---|---|
| 22, 23, 24 and 27 October 2025 | training the model |
| 25, 26 and 28 October 2025 | the limit of the model. The limits of the miss check and the drift check come from 28 October alone |

One file is one UTC day (Universal Time, 5 hours 30 minutes behind India). It covers 05:30 in the morning to 05:30 the next morning in India.

The archive also puts a few older reports into each file. In the 13 practice files these are 54 to 261 reports per file, from 1 to 4 planes. In the five files in `data/more/` they are 12 to 146 reports. `load.py` leaves them out, because they belong to a day before.

## What was kept

1. Only planes in the air. Reports from the ground are out.
2. Only reports that the plane itself sent (the source in the archive starts with `adsb`).
3. Only reports within 150 km of one of six airports (earth radius 6371 km, haversine formula):

| Airport | Latitude | Longitude |
|---|---|---|
| Delhi | 28.5665 | 77.1031 |
| Mumbai | 19.09 | 72.87 |
| Bengaluru | 13.2 | 77.7 |
| Hyderabad | 17.24 | 78.43 |
| Kolkata | 22.65 | 88.45 |
| Chennai | 12.99 | 80.17 |

4. Planes whose id starts with `~` are out (their id is not a real one). Owner names were not copied.

## Columns

Most numbers are stored as whole numbers because that packs smaller. Divide by the number in the last column to get the real value.

| Column | Meaning | Divide by |
|---|---|---|
| icao | id of the plane, 6 letters and digits | |
| type | plane model, for example A20N | |
| time | seconds since 1 January 1970, UTC | 100 |
| lat, lon | position the plane says it has, in degrees | 100000 |
| height_ft | height from air pressure, in feet | 1 |
| speed_kt | speed over the ground, in knots (1 knot = 1.852 km/h) | 10 |
| direction_deg | direction of movement, 0 = north, 90 = east | 10 |
| gps_height_ft | height from GPS, in feet | 1 |
| nic, nac_p | how good the plane says its own GPS is, higher is better, -1 = not sent | 1 |

Most planes send their GPS height as the difference to the pressure height, in steps of 25 ft. This scale ends at 3,150 ft (readsb, `mode_s.c`), so a difference of 3,150 ft can also mean more. The GPS height counts from another zero level than the pressure height, so the two differ on a normal flight too.

Rows are sorted by plane, then by time. An empty value means the plane didn't send that number.

## In the original archive

Each plane has one file, `traces/xx/trace_full_<icao>.json`. It is packed with gzip although the name doesn't say so. `timestamp` is the start time and `trace` is a list of reports. In each report: 0 = seconds after the start, 1 = latitude, 2 = longitude, 3 = height or the word "ground", 4 = speed, 5 = direction, 8 = extra details or empty (`nic` and `nac_p` are in here, in about 1 of 4 reports), 9 = source, 10 = GPS height. The full description is in README-json.md of https://github.com/wiedehopf/readsb.

## The list of towns

`towns.csv` names the 343 towns with more than 5,000 people within 150 km of Delhi airport. It comes from [GeoNames](https://www.geonames.org), file `cities5000.zip`, downloaded on 27 December 2026, under the licence CC BY 4.0. `python src/fetch_towns.py` makes it again. I took out the entries that are only a part of a town. The project uses it to say which town is nearest to a place on the map.
