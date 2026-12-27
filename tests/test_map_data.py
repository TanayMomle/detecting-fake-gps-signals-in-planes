import pytest

from distance import AIRPORTS, distance_km
from map_data import km_east_north


def test_km_east_and_north():
    # Delhi airport is at 28.5665, 77.1031, and one degree is 2 x pi x 6371 / 360 = 111.195 km
    # one degree further north and east: 111.195 km north, and the cosine of 29.0665 degrees is 0.87406,
    # so 111.195 x 0.87406 = 97.19 km east
    assert km_east_north(29.5665, 78.1031) == pytest.approx((97.19, 111.195), abs=0.005)
    # half a degree south and 0.1 degrees west: the cosine of 28.3165 degrees is 0.88034
    assert km_east_north(28.0665, 77.0031) == pytest.approx((-9.789, -55.597), abs=0.005)


def test_the_flat_map_keeps_the_distance():
    # a corner of the map, about 150 km from the airport
    east, north = km_east_north(29.52, 78.19)
    assert (east**2 + north**2) ** 0.5 == pytest.approx(distance_km(29.52, 78.19, *AIRPORTS["Delhi"]), abs=0.1)
