import pandas as pd
import pytest

from miss_check import alarms, find_misses, limit_km, miss_parts, miss_table, over_limit

DAY = pd.Timestamp("2025-11-02")


def pair(seconds, place, start=(28.5665, 77.1031), speeds=(450.0, 450.0), directions=(90.0, 90.0), flights=(1, 1)):
    """two reports in a row, the first one at start and the second one at place"""
    return pd.DataFrame({
        "icao": "800001", "flight": flights, "airport": "Delhi", "time": DAY + pd.to_timedelta([0, seconds], unit="s"),
        "lat": [start[0], place[0]], "lon": [start[1], place[1]], "speed_kt": speeds, "direction_deg": directions,
    })


def test_miss_of_a_plane_that_flies_east():
    # 450 knots are 833.4 km/h, so 2.315 km in 10 s. One degree of longitude is 97.658 km at Delhi,
    # so the plane should be 0.0237 degrees further east. It claims to be 0.09 degrees too far north: 10.0 km
    assert find_misses(pair(10, (28.5665, 77.1268))).km[0] == pytest.approx(0, abs=0.01)
    assert find_misses(pair(10, (28.6565, 77.1268))).km[0] == pytest.approx(10.0, abs=0.01)


def test_mean_of_both_reports():
    # 360 knots are 666.72 km/h. First north, then east: the mean is 333.36 km/h to the north and as much to the east.
    # In 60 s that makes 5.556 km each. The plane claims that it didn't move, so the miss is 5.556 x 1.4142 = 7.857 km
    misses = find_misses(pair(60, (28.5665, 77.1031), speeds=(360.0, 360.0), directions=(0.0, 90.0)))
    assert misses.km[0] == pytest.approx(7.857, abs=0.001)


def test_skipped_pairs():
    place = (28.5665, 77.1268)
    assert len(find_misses(pair(10, place))) == 1
    assert len(find_misses(pair(0, place))) == 0
    assert len(find_misses(pair(10, place, speeds=(450.0, None)))) == 0
    assert len(find_misses(pair(10, place, directions=(None, 90.0)))) == 0
    assert len(find_misses(pair(10, place, flights=(1, 2)))) == 0


def test_first_limit():
    # 10 s: 0.3 + 0.9 = 1.2 km. 60 s: 0.3 + 5.4 = 5.7 km. 61 s: 0.15 x 61 = 9.15 km. 900 s: 135 km
    assert limit_km(pd.Series([10, 60, 61, 900])) == pytest.approx([1.2, 5.7, 9.15, 135])


def test_over_the_limit():
    # after 10 s a miss of exactly 1.2 km is still allowed
    misses = pd.DataFrame({"seconds": [10, 10, 61], "km": [1.2, 1.21, 9.1]})
    assert over_limit(misses).km.tolist() == [1.21]


def test_along_and_across():
    # the plane should be 0.0237 degrees further east. It claims 0.0474, that is 2.315 km too far ahead,
    # and 0.01 degrees too far north, that is 1.112 km to the side. At 450 knots 2.315 km are 10 seconds of flight
    ahead = find_misses(pair(10, (28.5765, 77.1505)))
    assert ahead.along_seconds[0] == pytest.approx(10, abs=0.02)
    assert ahead.across_km[0] == pytest.approx(1.112, abs=0.001)
    # a plane that didn't move is 10 seconds behind
    assert find_misses(pair(10, (28.5665, 77.1031))).along_seconds[0] == pytest.approx(-10, abs=0.02)


def test_slow_planes_count_as_60_knots():
    # at 0 knots the plane should stay. 0.01 degrees north are 1.112 km, at 60 knots (0.030867 km/s) that takes 36.02 s
    misses = find_misses(pair(10, (28.5765, 77.1031), speeds=(0.0, 0.0), directions=(0.0, 0.0)))
    assert misses.along_seconds[0] == pytest.approx(36.02, abs=0.01)


def test_alarms():
    # all three are over the limit of 1.2 km. The first one is only on the path, the second one 1.5 km to the side,
    # the third one 40 seconds too far ahead
    misses = pd.DataFrame({
        "seconds": 10, "km": [2, 2, 9], "along_seconds": [9, 6, 40], "across_km": [0.1, 1.5, 0.1]})
    assert alarms(misses).km.index.tolist() == [1, 2]


def test_final_limit():
    # after 10 s the final limit is 1.14 x 1.2 = 1.368 km
    misses = pd.DataFrame({"seconds": 10, "km": [1.36, 1.37], "along_seconds": 0.0, "across_km": [1.36, 1.37]})
    assert alarms(misses).km.tolist() == [1.37]


def test_a_real_pair():
    # plane 801594 on 5 November, 10:07:10.58 and 10:07:16.57 Indian time, worked out by hand.
    # It should have moved 1.384 km west and 1.248 km south, but it moved 1.293 km east and 1.833 km north.
    # So it is 2.677 km too far east and 3.080 km too far north: 4.081 km. It claims to fly west at 97 knots
    # (0.0499 km/s), so 2.677 km are 53.65 seconds behind. The final limit after 5.99 s is 0.957 km
    misses = find_misses(pair(5.99, (29.10773, 77.58344), start=(29.09125, 77.57013), speeds=(1139.2, 97.0), directions=(224.7, 270.0)))
    assert misses.km[0] == pytest.approx(4.081, abs=0.001)
    assert misses.along_seconds[0] == pytest.approx(-53.65, abs=0.02)
    assert misses.across_km[0] == pytest.approx(3.080, abs=0.001)
    assert len(alarms(misses)) == 1


def test_miss_parts():
    # the same two reports as in test_a_real_pair: 2.677 km too far east and 3.080 km too far north after 5.99 seconds
    parts = miss_parts(pair(5.99, (29.10773, 77.58344), start=(29.09125, 77.57013), speeds=(1139.2, 97.0), directions=(224.7, 270.0)))
    assert parts.loc[1].tolist() == pytest.approx([5.99, 2.677, 3.080], abs=0.001)
    # the first report has no report before it, and after 0 seconds there are seconds but no miss
    assert parts.loc[0].isna().all()
    assert miss_parts(pair(0, (28.5665, 77.1268))).loc[1].isna().tolist() == [False, True, True]


def test_across_for_a_slanted_path():
    # the plane claims to fly north-east but didn't move. It is 10 seconds behind and not at all to the side
    misses = find_misses(pair(10, (28.5665, 77.1031), directions=(45.0, 45.0)))
    assert misses.along_seconds[0] == pytest.approx(-10, abs=0.001)
    assert misses.across_km[0] == pytest.approx(0, abs=0.001)


def test_miss_table_keeps_every_report():
    # the first report has no miss, the second one is the plane that didn't move for 10 seconds at 450 knots
    table = miss_table(pair(10, (28.5665, 77.1031)))
    assert table.km.isna().tolist() == [True, False]
    assert table.km[1] == pytest.approx(2.315, abs=0.001)
