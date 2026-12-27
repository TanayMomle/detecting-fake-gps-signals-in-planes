import pandas as pd

from gps_height import count_steps, height_difference, normal_difference, wrong_heights


def reports(*rows):
    return pd.DataFrame(rows, columns=["day", "icao", "height_ft", "gps_height_ft"])


def test_height_difference():
    # 9,000 - 8,500 = 500 ft above, 5,350 - 8,500 = -3,150 ft, so below
    assert height_difference(reports(("d", "a", 8500, 9000), ("d", "a", 8500, 5350))).tolist() == [500, -3150]


def test_wrong_heights():
    # 2,975 ft below is still fine, 3,000 ft is wrong. 3,000 ft above is no sign of a fake here
    # without one of the two heights nothing can be said
    table = reports(("d", "a", 10000, 7025), ("d", "b", 10000, 7000), ("d", "c", 10000, 13000), ("d", "e", 10000, None),
                    ("d", "f", None, 7000))
    assert wrong_heights(table).icao.tolist() == ["b"]


def test_normal_difference():
    # differences: 100 and 300 below 10,000 ft, 900 from 10,000 ft on, 2,000 from 30,000 ft on. The middle of all four is 600
    table = normal_difference(reports(("d", "a", 5000, 5100), ("d", "a", 9999, 10299), ("d", "a", 10000, 10900),
                                      ("d", "a", 35000, 37000), ("d", "a", 35000, None))).set_index("pressure_height_ft")
    assert table.reports.tolist() == [4, 2, 1, 0, 1]
    assert table.loc["all", ["lowest", "middle", "highest"]].tolist() == [100, 600, 2000]
    assert table.loc["below 10,000", ["lowest", "middle", "highest"]].tolist() == [100, 200, 300]


def test_count_steps():
    # plane a is 1,200 ft below in two reports of one day and once on the next day, plane b is 3,100 ft below
    table = count_steps(reports(("d1", "a", 5000, 3800), ("d1", "a", 5000, 3800), ("d2", "a", 5000, 3800),
                                ("d1", "b", 5000, 1900))).set_index("feet_below")
    assert table.loc[1000].tolist() == [4, 3]
    assert table.loc[1500].tolist() == [1, 1]
    assert table.loc[3000].tolist() == [1, 1]
    assert table.loc[3500].tolist() == [0, 0]
