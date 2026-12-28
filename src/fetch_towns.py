"""Makes towns.csv: the towns with more than 5,000 people within 150 km of Delhi airport.

    python src/fetch_towns.py

The names and places come from GeoNames (geonames.org), licence CC BY 4.0. The download has 6 MB.
"""
import csv
import io
import urllib.request
import zipfile

from distance import AIRPORTS, distance_km

ADDRESS = "https://download.geonames.org/export/dump/cities5000.zip"
FARTHEST_KM = 150
# columns of the GeoNames table, see its readme.txt
GEONAMES_ID, NAME, LAT, LON, KIND, PEOPLE = 0, 2, 4, 5, 7, 14
PART_OF_A_TOWN = "PPLX"


def towns_near_delhi(lines):
    """one row for each town: name, lat, lon, people, number at GeoNames"""
    rows = [line.rstrip("\n").split("\t") for line in lines]
    return sorted([r[NAME], r[LAT], r[LON], r[PEOPLE], r[GEONAMES_ID]] for r in rows
                  if r[KIND] != PART_OF_A_TOWN
                  and distance_km(float(r[LAT]), float(r[LON]), *AIRPORTS["Delhi"]) <= FARTHEST_KM)


def main():
    with urllib.request.urlopen(ADDRESS, timeout=60) as answer:
        archive = zipfile.ZipFile(io.BytesIO(answer.read()))
    towns = towns_near_delhi(archive.read("cities5000.txt").decode("utf-8").split("\n")[:-1])
    with open("towns.csv", "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows([["town", "lat", "lon", "people", "geonames_id"], *towns])
    print(f"{len(towns)} towns written to towns.csv")


if __name__ == "__main__":
    main()
