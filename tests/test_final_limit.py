import pandas as pd

from final_limit import factor_for


def test_factor():
    # after 10 seconds the first limit is 1.2 km, so the misses are 3, 2, 1.254 and 0.5 times the limit.
    # The last flight is 6 times over it, but only on its own path. In 4,915 flights 2 may get an alarm,
    # so the third flight decides: 1.254, rounded up to 1.26
    misses = pd.DataFrame({
        "flight": [1, 1, 2, 3, 4, 5], "seconds": 10, "km": [3.6, 0.1, 2.4, 1.505, 0.6, 7.2],
        "along_seconds": 0.0, "across_km": [3.6, 0.1, 2.4, 1.505, 0.6, 0.0]})
    assert factor_for(misses, 4915) == 1.26
    # in 1,999 flights none may get an alarm, so the first flight decides
    assert factor_for(misses, 1999) == 3
