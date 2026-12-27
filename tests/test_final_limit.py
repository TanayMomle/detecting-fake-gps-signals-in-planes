import pandas as pd

from final_limit import factor_for, highest_without_alarm, lowest_limit


def test_lowest_limit():
    # in 4,000 flights 2 may get an alarm, so the third highest value decides: 4.321, rounded up to 4.33
    assert lowest_limit(pd.Series([1.0, 9.0, 4.321, 7.0]), 4000) == 4.33
    # in 3,999 flights only 1 may get an alarm
    assert lowest_limit(pd.Series([1.0, 9.0, 4.321, 7.0]), 3999) == 7


def test_highest_without_alarm():
    # in 4,000 flights 2 may get an alarm, so the third highest value is the first one without. It isn't rounded
    assert highest_without_alarm(pd.Series([0.2, 0.99, 0.98765, 0.999]), 4000) == 0.98765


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


def test_only_the_highest_miss_of_a_flight_counts():
    # flight 1 has three misses of 0.9, 1.0 and 1.1 times the limit of 1.2 km, so it counts with 1.1
    misses = pd.DataFrame({"flight": 1, "seconds": 10, "km": [1.08, 1.2, 1.319], "along_seconds": 0.0, "across_km": [1.08, 1.2, 1.319]})
    assert factor_for(misses, 1000) == 1.1
