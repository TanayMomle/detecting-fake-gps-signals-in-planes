import pandas as pd

from crowded_places import describe_places, mark_crowded, nearest_town

TOWNS = pd.DataFrame({"town": ["Northtown", "Southtown"], "lat": [29.5665, 28.0], "lon": [77.1031, 77.1031]})


def positions(*groups):
    """groups of (how many, latitude), all on the longitude of Delhi airport, each position from another plane"""
    lat = [place for count, place in groups for _ in range(count)]
    return pd.DataFrame({"icao": [f"80{i:04}" for i in range(len(lat))], "lat": lat, "lon": 77.1031,
                         "time": pd.Timestamp("2025-11-02")})


def test_ten_positions_are_crowded_and_nine_are_not():
    assert mark_crowded(positions((10, 29.0))).place.tolist() == [0] * 10
    assert mark_crowded(positions((9, 29.0))).place.tolist() == [-1] * 9


def test_close_means_5_km():
    # one degree north is 111.195 km, so 0.0449 degrees are 4.99 km and 0.0451 degrees are 5.01 km
    assert (mark_crowded(positions((5, 29.0), (5, 29.0449))).place == 0).all()
    assert (mark_crowded(positions((5, 29.0), (5, 29.0451))).place == -1).all()


def test_nearest_town():
    # 0.1 degrees are 11.12 km
    town, km = nearest_town(29.4665, 77.1031, TOWNS)
    assert (town, round(km, 2)) == ("Northtown", 11.12)


def test_describe():
    # 8 positions at 29.5465 and 4 at 29.5765: the middle is 29.5465 + 0.03 x 4 / 12 = 29.5565
    # that is 0.99 degrees (110.1 km) north of Delhi airport and 0.01 degrees (1.1 km) from Northtown
    marked = mark_crowded(positions((8, 29.5465), (4, 29.5765), (3, 28.0)))
    place, = describe_places(marked, TOWNS).to_dict("records")
    assert place == {"lat": 29.5565, "lon": 77.1031, "positions": 12, "planes": 12, "days": 1,
                     "km_from_delhi_airport": 110.1, "nearest_town": "Northtown", "km_from_town": 1.1}
