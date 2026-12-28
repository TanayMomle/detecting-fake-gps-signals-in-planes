"""Makes one day file from the original archive of adsb.lol.

    python src/fetch.py 2025-11-02 data/check

It downloads 3 to 4 GB into the folder and deletes them at the end. If it stops, run it again and it continues.
"""
import gzip
import json
import shutil
import sys
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from distance import nearest_airport
from load import DIVIDE_BY, TIME_STEPS_PER_SECOND

LIST = "https://raw.githubusercontent.com/adsblol/globe_history_{year}/main/PREFERRED_RELEASES.txt"
FARTHEST_KM = 150
# a bit larger than the six circles of 150 km, so that most of the world is skipped without the slow formula
SOUTH, NORTH, WEST, EAST = 11, 31, 71, 91
TRIES = 20
WAIT_SECONDS = 5

NAMES = pa.dictionary(pa.int32(), pa.string())
COLUMNS = pa.schema([
    ("icao", NAMES), ("type", NAMES), ("time", pa.int64()), ("lat", pa.int32()), ("lon", pa.int32()),
    ("height_ft", pa.int32()), ("speed_kt", pa.int32()), ("direction_deg", pa.int32()), ("gps_height_ft", pa.int32()),
    ("nic", pa.int8()), ("nac_p", pa.int8()),
])


def links_for(date, releases):
    """the links of all parts of one day; releases is the text of PREFERRED_RELEASES.txt"""
    for line in releases.splitlines():
        if f"/v{date.replace('-', '.')}-" in line:
            return line.strip().split(",")
    raise SystemExit(f"The archive has no day {date}. Write the date like 2025-11-02.")


def download(link, path):
    """loads a file and continues where an earlier try broke off"""
    for _ in range(TRIES):
        try:
            with urlopen(Request(link, method="HEAD"), timeout=60) as answer:
                size = int(answer.headers["Content-Length"])
            have = path.stat().st_size if path.exists() else 0
            if have == size:
                return
            with urlopen(Request(link, headers={"Range": f"bytes={have}-"}), timeout=60) as answer:
                # status 206 means the server sends only the missing rest
                with open(path, "ab" if answer.status == 206 else "wb") as out:
                    shutil.copyfileobj(answer, out, 1 << 20)
        except (OSError, HTTPException) as problem:
            print(f"{path.name}: {problem}. Trying again.")
            time.sleep(WAIT_SECONDS)
    raise SystemExit(f"{path.name} did not arrive after {TRIES} tries. Check the internet and run the same command again, it continues.")


class Joined:
    """reads the parts one after the other, as if they were one file"""

    def __init__(self, paths):
        self.files = [open(path, "rb") for path in paths]

    def read(self, size):
        while self.files:
            data = self.files[0].read(size)
            if data:
                return data
            self.files.pop(0).close()
        return b""


def reports_of(plane):
    """the reports of one plane that DATA.md keeps, still in the units of the archive"""
    if plane["icao"].startswith("~"):
        return []
    rows = []
    for report in plane["trace"]:
        seconds, lat, lon, height, speed, direction = report[:6]
        if height == "ground" or not (SOUTH < lat < NORTH and WEST < lon < EAST) or not report[9].startswith("adsb"):
            continue
        extra = report[8] or {}
        rows.append((plane["icao"], plane.get("t", ""), plane["timestamp"] + seconds, lat, lon, height, speed, direction,
                     report[10], extra.get("nic", -1), extra.get("nac_p", -1)))
    if not rows:
        return []
    _, km = nearest_airport([row[3] for row in rows], [row[4] for row in rows])
    return [row for row, far in zip(rows, km) if far <= FARTHEST_KM]


def read_archive(parts):
    """goes through the tar once and collects the reports of all planes"""
    rows = []
    with tarfile.open(fileobj=Joined(parts), mode="r|") as tar:
        for member in tar:
            if "/trace_full_" in member.name:
                # the files are packed with gzip although the name doesn't say so
                rows += reports_of(json.loads(gzip.decompress(tar.extractfile(member).read())))
    return rows


def to_table(rows):
    """whole numbers in the same columns as the files in data/"""
    table = pd.DataFrame(rows, columns=COLUMNS.names).sort_values(["icao", "time"], kind="stable")
    table["time"] *= TIME_STEPS_PER_SECOND
    for column, divider in DIVIDE_BY.items():
        table[column] = table[column].astype(float) * divider
    for column in COLUMNS.names[2:]:
        table[column] = np.rint(table[column].astype(float)).astype("Int64")
    return pa.Table.from_pandas(table, schema=COLUMNS, preserve_index=False).replace_schema_metadata(None)


def fetch(date, folder):
    result = Path(folder) / f"{date}.parquet"
    if result.exists():
        raise SystemExit(f"{result} is already there. Choose another folder.")
    result.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(LIST.format(year=date[:4]), timeout=60) as answer:
        links = links_for(date, answer.read().decode())
    parts = [result.parent / link.rsplit("/", 1)[1] for link in links]
    with ThreadPoolExecutor() as pool:
        list(pool.map(download, links, parts))
    table = to_table(read_archive(parts))
    pq.write_table(table, result, compression="zstd")
    for part in parts:
        part.unlink()
    print(f"{result}: {table.num_rows} reports")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Write it like this: python src/fetch.py 2025-11-02 data/check")
    fetch(*sys.argv[1:])
