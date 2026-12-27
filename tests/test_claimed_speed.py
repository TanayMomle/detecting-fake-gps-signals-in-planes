import pandas as pd

from claimed_speed import both_sides, by_height, same_moment, share_round

T = pd.Timestamp("2025-11-03 12:00")


def jump(icao, wrong_side, wrong_speed, right_speed, height=3000, second=0, wrong_lat=29.0):
    """a jump between latitude 28.5 (right) and wrong_lat"""
    wrong, right = ("1", "2") if wrong_side == "1" else ("2", "1")
    row = {"day": "2025-11-03", "icao": icao, "wrong_side": wrong_side}
    for side, lat, speed in ((wrong, wrong_lat, wrong_speed), (right, 28.5, right_speed)):
        row |= {f"time_{side}": T + pd.Timedelta(seconds=second), f"lat_{side}": lat, f"lon_{side}": 77.0,
                f"height_ft_{side}": height, f"direction_deg_{side}": 90.0, f"speed_kt_{side}": speed}
    return row


def test_wrong_and_right_speed():
    speeds = both_sides(pd.DataFrame([
        jump("800001", "2", 97.0, 250.0), jump("800002", "1", 98.0, 300.0), jump("800003", "unknown", 1.0, 2.0)]))
    assert speeds.icao.tolist() == ["800001", "800002"]
    assert speeds.speed_wrong.tolist() == [97, 98]
    assert speeds.speed_right.tolist() == [250, 300]
    assert speeds.lat.tolist() == [29, 29]


def test_by_height():
    # exactly 5,000 ft belongs to the second row, the plane without a claimed speed is left out
    table = by_height(both_sides(pd.DataFrame([
        jump("800001", "2", 90.0, 200.0, height=4999), jump("800002", "2", 100.0, 240.0, height=4000),
        jump("800003", "2", 97.0, 250.0, height=5000), jump("800004", "2", None, 250.0, height=5000)])))
    assert table.to_numpy().tolist() == [
        ["2025-11-03", "under 5,000 ft", 2, 95.0, 220.0], ["2025-11-03", "5,000 to 10,000 ft", 1, 97.0, 250.0]]


def test_same_moment():
    # 0.01 degrees north are 1.112 km. The third plane comes 11 seconds after the first and 1 second after the second
    pairs = same_moment(both_sides(pd.DataFrame([
        jump("800001", "2", 97.0, 250.0), jump("800002", "2", 97.0, 200.0, second=10, wrong_lat=29.01),
        jump("800003", "2", 97.0, 300.0, second=11, wrong_lat=29.01)])))
    assert pairs[["icao_a", "icao_b", "km"]].to_numpy().tolist() == [["800001", "800002", 1.112], ["800002", "800003", 0.0]]


def test_one_plane_is_no_pair():
    # jump in and jump out with the same report in the wrong place
    assert len(same_moment(both_sides(pd.DataFrame([jump("800001", "2", 97.0, 250.0), jump("800001", "1", 97.0, 260.0)])))) == 0


def test_share_round():
    # 97.2 knots are 50.0 m/s and 19.4 knots are 10.0 m/s. 100 knots are 51.4 m/s and 107 knots are 55.0 m/s
    assert share_round(pd.Series([97.2, 19.4, 100, 107, None])) == 0.5
