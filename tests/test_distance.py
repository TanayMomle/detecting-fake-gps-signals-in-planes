from math import pi

import pytest

from distance import distance_km, nearest_airport


def test_one_degree_north():
    # one degree is the circle around the earth divided by 360: 2 * pi * 6371 / 360 = 111.195 km
    assert distance_km(28, 77, 29, 77) == pytest.approx(111.195, abs=0.001)


def test_one_degree_east_is_half_as_long_at_60_degrees():
    # cos(60) = 0.5, so 111.195 / 2 = 55.597. The straight way over the ball is a tiny bit shorter.
    assert distance_km(60, 10, 60, 11) == pytest.approx(55.597, abs=0.002)


def test_quarter_of_the_earth():
    assert distance_km(0, 0, 90, 0) == pytest.approx(pi * 6371 / 2)


def test_nearest_airport():
    # 0.5 degrees north of Delhi is 55.6 km away, 0.1 degrees south of Chennai is 11.1 km away
    names, km = nearest_airport([29.0665, 12.89], [77.1031, 80.17])
    assert list(names) == ["Delhi", "Chennai"]
    assert km == pytest.approx([55.597, 11.119], abs=0.001)
