import pandas as pd

from compare import compare


def test_compare():
    one = pd.DataFrame({"icao": ["a", "a", "b"], "type": ["X", "X", "Y"], "lat": [10, 20, 30], "speed_kt": [5, None, None]})
    two = pd.DataFrame({"icao": ["a", "a", "b"], "type": ["X", "X", "Z"], "lat": [10, 21, 30], "speed_kt": [5, None, 7]})
    assert compare(one, two) == [
        "rows: 3 and 3", "planes: 2 and 2", "icao: 0 different", "type: 1 different",
        "lat: 1 different, largest difference 1, empty in only one file 0",
        # the second row is empty in both files, so it is the same. The third is empty in one.
        "speed_kt: 1 different, largest difference 0, empty in only one file 1",
    ]
    assert compare(one, two.head(2))[0] == "rows: 3 and 2"
