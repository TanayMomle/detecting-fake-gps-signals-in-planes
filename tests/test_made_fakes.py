import numpy as np
import pandas as pd
import pytest

from distance import distance_km
from made_fakes import add_fakes, make_fakes, move, pick_part, shift_km


def test_pick_part():
    # 11 reports, one every 30 seconds, the last one after 300 seconds
    seconds = np.arange(0, 301, 30)
    parts = [pick_part(seconds, np.random.default_rng(seed)) for seed in range(300)]
    starts, ends = np.array(parts).T
    assert starts.min() >= 30 and ends.max() < 300
    # 4 reports need at least 90 seconds here, and from 30 to 300 there are 270
    assert (ends - starts).min() >= 90 and (ends - starts).max() < 270


def test_length_of_the_part():
    # a report every second for an hour, so nothing but the length limits the part
    seconds = np.arange(3601)
    lengths = [end - start for start, end in (pick_part(seconds, np.random.default_rng(seed)) for seed in range(300))]
    assert 60 <= min(lengths) < 70 and 410 < max(lengths) <= 420


def test_part_with_too_few_reports_is_picked_again():
    # only between 200 and 203 seconds there are 4 reports, so each part has to cover them
    seconds = np.array([0, 200, 201, 202, 203, 600])
    for seed in range(50):
        start, end = pick_part(seconds, np.random.default_rng(seed))
        assert start <= 200 and end >= 203


def test_flight_without_room():
    # all reports but the last one come in the first 30 seconds, and there no fake can start
    assert pick_part(np.array([0, 5, 10, 15, 20, 25, 400]), np.random.default_rng(1)) is None


def test_jump():
    # the fake goes from 45 to 100 seconds, so the reports at 60 and 90 move by the full 5 km
    assert shift_km("jump", 5, np.array([0, 30, 60, 90, 120]), 45, 100).tolist() == [0, 0, 5, 5, 0]


def test_drift():
    # 80 seconds up to 8 km, so 0.1 km for each second. At 130 seconds the position is true again
    assert shift_km("drift", 8, np.array([0, 40, 60, 80, 120, 130]), 40, 120).tolist() == [0, 0, 2, 4, 8, 0]


def test_move():
    # one degree of latitude is 111.195 km. At 60 degrees north a degree of longitude is half of that
    assert move(28.0, 77.0, 111.195, 0) == pytest.approx((29.0, 77.0), abs=1e-5)
    assert move(60.0, 77.0, 111.195, 90) == pytest.approx((60.0, 79.0), abs=1e-5)
    # 5 km to the south-west: 5 x 0.70711 = 3.5355 km south and west, 0.031796 degrees, and twice that for the longitude
    assert move(60.0, 77.0, 5, 225) == pytest.approx((59.968204, 76.936409), abs=1e-6)


def three_flights():
    # each flight stands still for 10 minutes and sends a report every 10 seconds
    return pd.concat([pd.DataFrame({
        "flight": number, "time": pd.Timestamp("2025-10-29") + pd.to_timedelta(np.arange(0, 601, 10), unit="s"),
        "lat": 28.0, "lon": 77.0, "speed_kt": 0.0}) for number in (4, 7, 9)], ignore_index=True)


def test_make_fakes():
    flights = three_flights()
    copies = make_fakes(flights, "jump", 5, 2, np.random.default_rng(1))
    # two different flights with all their 61 reports
    assert copies.flight.value_counts().tolist() == [61, 61]
    assert copies.groupby("flight").fake.sum().min() >= 4
    # the reports of a fake are 5 km away in one direction, all others didn't move
    moved = distance_km(28.0, 77.0, copies.lat, copies.lon)
    assert moved[copies.fake].to_numpy() == pytest.approx(5, abs=0.01)
    assert (moved[~copies.fake] == 0).all()
    assert copies[copies.fake].groupby("flight").lat.nunique().tolist() == [1, 1]
    # the flights themselves stay as they were, and so do the other columns
    assert flights.equals(three_flights())
    assert (copies.speed_kt == 0).all()


def test_same_seed_same_fakes():
    first, again, other = (make_fakes(three_flights(), "drift", 5, 2, np.random.default_rng(seed)) for seed in (1, 1, 2))
    assert first.equals(again) and not first.equals(other)


def test_fakes_go_in_every_direction():
    # 40 jumps have to go north and south, and east and west
    copies = pd.concat([make_fakes(three_flights(), "jump", 5, 2, np.random.default_rng(seed)) for seed in range(20)])
    assert copies.lat.min() < 27.99 and copies.lat.max() > 28.01
    assert copies.lon.min() < 76.99 and copies.lon.max() > 77.01


def test_each_flight_gets_its_own_fake():
    # flight 4 jumps by 5 km, flight 9 drifts up to 2 km, and flight 7 stays as it was
    copies = add_fakes(three_flights(), {4: ("jump", 5), 9: ("drift", 2)}, np.random.default_rng(1))
    assert len(copies) == 3 * 61
    moved = distance_km(28.0, 77.0, copies.lat, copies.lon)
    furthest = moved.groupby(copies.flight).max()
    assert furthest[4] == pytest.approx(5, abs=0.01) and furthest[7] == 0 and 1 < furthest[9] < 2.01
    # a jump has one place, a drift has a new one for each report
    places = copies[copies.fake].groupby("flight").lat.nunique()
    assert places[4] == 1 and places[9] >= 4 and 7 not in places


def flight_without_room(number):
    # 5 reports, 8 minutes apart, so no 4 of them lie within 7 minutes
    return pd.DataFrame({"flight": number, "time": pd.Timestamp("2025-10-29") + pd.to_timedelta(np.arange(5) * 480, unit="s"),
                         "lat": 28.0, "lon": 77.0, "speed_kt": 0.0})


def test_another_flight_takes_the_place():
    # flights 4, 7 and 9 have room, 1 and 5 have none. So 3 fakes always end up in 4, 7 and 9, whichever flights come first
    flights = pd.concat([flight_without_room(1), three_flights(), flight_without_room(5)], ignore_index=True)
    for seed in range(5):
        copies = make_fakes(flights, "jump", 5, 3, np.random.default_rng(seed))
        assert sorted(copies.flight.unique()) == [4, 7, 9]
        assert copies.groupby("flight").size().tolist() == [61, 61, 61]
        assert copies.groupby("flight").fake.sum().min() >= 4


def test_a_flight_without_room_stays_as_it_is():
    copies = add_fakes(flight_without_room(1), {1: ("jump", 5)}, np.random.default_rng(1))
    assert not copies.fake.any() and (copies.lat == 28.0).all()
