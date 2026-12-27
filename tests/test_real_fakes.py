import pandas as pd

from real_fakes import count_catches, count_changes, count_checks, planes_at


def test_planes_at_the_place():
    # one degree north is 111.195 km, so 0.0449 degrees are 4.99 km and 0.0451 degrees are 5.01 km
    reports = pd.DataFrame({"icao": ["a", "a", "b"], "lat": [29.0, 29.0449, 29.0451], "lon": 77.0})
    assert planes_at(reports, pd.Series({"lat": 29.0, "lon": 77.0})) == {"a"}


def test_catches():
    # at the place: a, b, c, d. The jump rule catches a and b, the miss check b and c. e was never there
    table = count_catches({"2025-11-02": (set("abcd"), set("ab"), set("bce")), "2025-11-03": (set("a"), set(), set())})
    assert table.to_numpy().tolist() == [
        ["2025-11-02", 4, 2, 2, 3, 2, 1], ["2025-11-03", 1, 0, 0, 0, 1, 0], ["all", 5, 2, 2, 3, 3, 1]]


def test_only_the_miss_check():
    # the jump rule misses c and d, and the miss check catches both. b is caught by both checks
    row = count_catches({"2025-11-02": (set("abcd"), set("ab"), set("bcd"))}).iloc[0]
    assert (row.missed_by_jump_rule, row.of_these_miss_check) == (2, 2)


def test_count_checks():
    # e was never at the place, so it doesn't count. On the first day b and c are caught, c by both checks
    table = count_checks({
        "2025-11-02": (set("abcd"), {"one": set("bc"), "two": set("ce")}),
        "2025-11-03": (set("ab"), {"one": set(), "two": set("a")})})
    assert table.columns.tolist() == ["day", "planes", "one", "two", "together"]
    assert table.values.tolist() == [["2025-11-02", 4, 2, 1, 2], ["2025-11-03", 2, 0, 1, 1], ["all", 6, 2, 2, 3]]


def test_count_changes():
    # first day: the new way loses a and b and wins c. e was never at the place. Second day: it loses a again
    assert count_changes({
        "2025-11-02": (set("abcd"), {"old_way": set("abde"), "new_way": set("cd")}),
        "2025-11-03": (set("ab"), {"old_way": set("ab"), "new_way": set("b")})}) == {"lost": 3, "won": 1}
