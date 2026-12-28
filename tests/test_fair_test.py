import numpy as np
import pandas as pd
import pytest

import fair_test
import fake_results
import model_results
from practice_marks import add_mark_4, compare_with_marks

DELHI, MUMBAI = (28.6, 77.1), (19.1, 72.9)


class SaysNo:
    """a model that never finds a fake"""
    def predict_proba(self, numbers):
        return np.zeros((len(numbers), 2))


def plane(icao, day, place, jump_km=0, feet=0):
    # stands still for 10 minutes and sends a report every 10 seconds. From 5 to 7 minutes it is moved north and its GPS height is wrong by so many feet
    seconds = np.arange(0, 601, 10)
    away = (seconds >= 300) & (seconds <= 420)
    return pd.DataFrame({
        "icao": icao, "type": "A320", "time": pd.Timestamp(f"{day} 10:00") + pd.to_timedelta(seconds, unit="s"),
        "lat": place[0] + away * jump_km / 111.195, "lon": place[1], "height_ft": 9000.0, "speed_kt": 0.0, "direction_deg": 90.0,
        "gps_height_ft": 9000.0 + away * feet})


def result(monkeypatch):
    # so few fakes and no other processes, so that the test is quick
    for module in (fake_results, model_results):
        monkeypatch.setattr(module, "FAKES", 2)
    for module in (fair_test, model_results):
        monkeypatch.setattr(module, "AT_ONCE", 1)
    # day 1: three planes at Delhi jump 30 km and get a wrong GPS height. At Mumbai one of 4 planes jumps 3 km, and its height is wrong too.
    # Only the miss check of the old way sees 3 km
    first = pd.concat([plane(icao, "2026-01-05", DELHI, 30, -3150) for icao in ("a", "b", "c")]
                      + [plane("d", "2026-01-05", MUMBAI, 3, -3150)] + [plane(icao, "2026-01-05", MUMBAI) for icao in ("e", "f", "g")], ignore_index=True)
    # day 2: three planes at Delhi jump 3 km. Their height is fine, so there is no real event
    second = pd.concat([plane(icao, "2026-01-06", DELHI, 3) for icao in ("a", "b", "c")] + [plane("h", "2026-01-06", MUMBAI)], ignore_index=True)
    made = pd.DataFrame({"kind": ["jump", "drift"], "size_km": [5, 20], "together": 95.0})
    practice = add_mark_4(compare_with_marks(made, made, 1), 78, 0)
    return fair_test.run({"2026-01-05": first, "2026-01-06": second}, {"models": {"one": SaysNo()}, "limits": pd.Series({"average": 0.5})},
                         {way: practice for way in ("old_way", "new_way")})


def test_run(monkeypatch):
    tables = result(monkeypatch)
    assert list(tables) == ["coverage", "marked_airport_days", "made_fakes", "made_fakes_before_the_end", "wrong_alarms", "judge",
                            "wrong_gps_heights", "marks"]
    marked = tables["marked_airport_days"].set_index(["way", "day"])
    assert marked.loc[("old_way", "2026-01-05")].tolist() == [3, 1, 0, 0, 0, 0]
    assert marked.loc[("old_way", "2026-01-06")].tolist() == [3, 0, 0, 0, 0, 0]
    assert marked.loc[("new_way", "2026-01-05")].tolist() == [3, 0, 0, 0, 0, 0]
    assert marked.loc[("new_way", "2026-01-06")].tolist() == [0] * 6
    # both Delhi days are marked, so the normal flights are the 4 and 1 at Mumbai. One of these 5 has an alarm and a wrong height
    wrong = tables["wrong_alarms"].set_index(["flights_of", "check"])
    assert wrong.loc[("airport days without a mark", "old_way")].tolist() == [5, 1, 200, 1, 1]
    assert wrong.loc[("airport days without a mark", "new_way")].tolist() == [5, 0, 0, 0, 0]
    # with all 11 flights the old way has 7 alarms, 4 of them with a wrong height. The new way only has the three jumps of 30 km
    assert wrong.loc[("all airport days", "old_way")].tolist() == [11, 7, 636.36, 7, 4]
    assert wrong.loc[("all airport days", "new_way")].tolist() == [11, 3, 272.73, 3, 3]
    judge = tables["judge"].set_index("day")
    assert judge.loc["2026-01-05"].tolist() == [3, 1, 0, 0, 0, 0] and judge.loc["2026-01-06"].tolist() == [0] * 6
    assert tables["wrong_gps_heights"].set_index("day").loc["all"].tolist() == [4, 4, 3, 100, 75]
    # 2 days at 6 airports are 12 airport days. The old way marks Delhi on day 2 although there was no event, the new way gets all right
    marks = tables["marks"].set_index("mark")
    # the 2 jumps of 5 km go to planes d and e. Both stand still, so the miss is 5 km and the old way sees both. The new way has only the drift check
    # with its 5.63 km: e has a sum of 5 km, d has its own 3 km on top. That is 1 of 2. The jump rule needs 20 km and sees none
    assert marks.old_way_fair.iloc[0] == "100.00" and marks.new_way_fair.iloc[0] == "50.00"
    assert marks.old_way_fair.iloc[3] == "11 of 12" and marks.old_way_state.iloc[3] == "failed"
    assert marks.new_way_fair.iloc[3] == "12 of 12" and marks.new_way_state.iloc[3] == "passed"
    assert marks.old_way_fair.iloc[2] == "200.00" and marks.old_way_state.iloc[2] == "failed"
    assert marks.new_way_fair.iloc[2] == "0.00" and marks.new_way_state.iloc[2] == "passed"


def test_the_fakes_go_into_normal_flights(monkeypatch):
    seen = []
    monkeypatch.setattr(fair_test, "count_fakes", lambda flights, trained, seed: seen.append((flights, seed)) or model_results.count_fakes(flights, trained, seed))
    result(monkeypatch)
    flights, seed = seen[0]
    assert seed == 2026
    assert set(flights.airport) == {"Mumbai"} and sorted(flights.icao.unique()) == ["d", "e", "f", "g", "h"]


def test_no_second_run(tmp_path, monkeypatch):
    monkeypatch.setattr(fair_test, "run", lambda *_: pytest.fail("it may not run"))
    (tmp_path / "marks.csv").write_text("mark")
    with pytest.raises(SystemExit, match="already has a fair result"):
        fair_test.main("data/more", tmp_path)


def test_folder_without_day_files(tmp_path):
    with pytest.raises(SystemExit, match="No day files"):
        fair_test.main(tmp_path, tmp_path / "results")
    assert not (tmp_path / "results").exists()


def test_main_writes_the_tables(tmp_path, monkeypatch):
    # two day files go in under their dates, and each table comes out as one file in a new folder
    for name in ("2026-01-05.parquet", "2026-01-06.parquet", "model.joblib"):
        (tmp_path / name).write_text("")
    monkeypatch.setattr(fair_test, "MODEL_FILE", tmp_path / "model.joblib")
    monkeypatch.setattr(fair_test, "read_reports", lambda file: file.name)
    monkeypatch.setattr(fair_test.joblib, "load", lambda file: "the model")
    monkeypatch.setattr(fair_test, "run", lambda days, trained, practice: {"marks": pd.DataFrame([[trained, *days.items(), *practice]])})
    fair_test.main(tmp_path, tmp_path / "new" / "results")
    row = pd.read_csv(tmp_path / "new" / "results" / "marks.csv").iloc[0].tolist()
    assert row == ["the model", "('2026-01-05', '2026-01-05.parquet')", "('2026-01-06', '2026-01-06.parquet')", "new_way", "old_way"]


def test_without_the_model(tmp_path, monkeypatch):
    (tmp_path / "2026-01-05.parquet").write_text("")
    monkeypatch.setattr(fair_test, "MODEL_FILE", tmp_path / "model.joblib")
    with pytest.raises(SystemExit, match="python src/model.py"):
        fair_test.main(tmp_path, tmp_path / "results")
