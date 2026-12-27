import pandas as pd

from wrong_side import Routes, find_wrong_side, wrong_reports

T = pd.Timestamp("2025-11-02")


def routes():
    """three planes at latitude 28, one of them reports twice, and one plane at latitude 29"""
    return Routes(pd.DataFrame({
        "icao": ["800001", "800001", "800002", "800003", "800004"],
        "lat": [28, 28, 28, 28, 29], "lon": 77.0,
    }))


def jumps(*places):
    table = pd.DataFrame(places, columns=["lat_1", "lat_2"])
    for side in ("1", "2"):
        table = table.assign(**{f"lon_{side}": 77.0, f"height_ft_{side}": 3000, f"speed_kt_{side}": 200.0, f"direction_deg_{side}": 90.0})
    return table.assign(icao="800009", type="A20N", time_1=T, time_2=T + pd.Timedelta(seconds=10))


def test_a_plane_counts_once():
    assert routes().planes_at([28, 29, 30], [77.0, 77.0, 77.0]).tolist() == [3, 1, 0]


def test_close_means_5_km():
    # one degree north is 111.195 km, so 0.0449 degrees are 4.99 km and 0.0451 degrees are 5.01 km
    assert routes().planes_at([28.0449, 28.0451], [77.0, 77.0]).tolist() == [3, 0]


def test_fewer_planes_is_the_wrong_side():
    found = find_wrong_side(jumps((28, 29), (29, 28), (30, 31)), routes())
    assert found.wrong_side.tolist() == ["2", "1", "unknown"]
    assert found[["planes_1", "planes_2"]].to_numpy().tolist() == [[3, 1], [1, 3], [0, 0]]


def test_a_single_wrong_report_counts_once():
    # the plane jumps from 28 to 29 and back, so the same report is the wrong side of both jumps
    there, back = jumps((28, 29)), jumps((29, 28)).assign(time_1=T + pd.Timedelta(seconds=10), time_2=T + pd.Timedelta(seconds=20))
    wrong = wrong_reports(find_wrong_side(pd.concat([there, back], ignore_index=True), routes()))
    assert wrong.lat.tolist() == [29]
    assert wrong.time.tolist() == [T + pd.Timedelta(seconds=10)]
