import pandas as pd

import page_numbers


def test_a_day_in_words():
    assert page_numbers.in_words("2025-11-02") == "2 November 2025"


def test_late_numbers(monkeypatch):
    # Hyderabad: 3 reports, then one report in 3 seconds, then 9 + 2 in 2 seconds, then nothing. The 4 at the end come after a pause and don't count
    seconds = pd.DataFrame({"second_india": [f"2026-11-18 20:02:{s}" for s in range(10, 18)], "Hyderabad": [3, 0, 1, 0, 9, 2, 0, 4]})
    days = pd.DataFrame({"airport": ["Delhi", "Chennai", "Hyderabad"], "flights": [17, 3, 30], "flights_on_their_path": [1, 3, 24]})
    monkeypatch.setattr(page_numbers, "read", {"after_the_test/one_late_batch": seconds, "after_the_test/marked_airport_days": days}.get)
    assert page_numbers.late_numbers() == {
        "batch_day": "18 November 2026", "quiet_from": "20:02:11", "quiet_seconds": 3, "quiet_reports": 1, "burst_seconds": 2, "burst_reports": 11,
        "mistake_flights": 33, "mistake_flights_on_path": 27}


def test_every_number_against_its_file():
    """the values stand in the files of results/. If a file changes, this shows which sentence on the page changes with it"""
    numbers = page_numbers.all_numbers()
    known = {
        "hour_day": "2 November 2025", "hour_start": "16:59", "hour_end": "17:59", "caught": 33, "on_map": 100, "wrong_on_map": 20, "caught_and_wrong": 18,
        "caught_not_wrong": 15, "no_big_jump": 13, "wrong_not_caught": 2, "near_meerut": 12, "near_airport": 7, "km_to_meerut": "10.8",
        "practice_days": 13, "first_jump_day": "30 October 2025", "last_jump_day": "5 November 2025", "most_jumps": 52, "most_jumps_elsewhere": 1,
        "fakes": 1500, "small_km": 1, "large_km": 5, "small_caught": 32.0, "large_caught": 93.9, "most_caught_day": "2 November 2025", "most_caught": 71, "wrong_height_that_day": 95,
        "closed_days": 10, "closed_year": "2026", "closed_flights": 46522, "all_flights_rate": 12.21, "marks": 4, "marks_passed": 3, "marks_failed": 1, "marked_airport_days": 9,
        "real_events": 0, "old_small": 25.9, "new_small": 58.8, "old_rate": "1.34", "new_rate": "1.81", "old_airport_days": "51 of 60",
        "new_airport_days": "50 of 60", "new_airport_days_practice": "77 of 78",
        "batch_day": "18 November 2026", "quiet_from": "20:02:11", "quiet_seconds": 33, "quiet_reports": 1, "burst_seconds": 2, "burst_reports": 28,
        "mistake_flights": 513, "mistake_flights_on_path": 459}
    assert numbers == known
