import gzip
import io
import json
import tarfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pyarrow.parquet as pq
import pytest

import fetch

START = 1762041600.0  # 2025-11-02 00:00:00 UTC


def report(seconds, lat, lon, height=35000, source="adsb_icao", extra=None):
    return [seconds, lat, lon, height, 448.13, 111.54, 0, 0, extra, source, 37125, 0, 0, 0]


def tiny_archive(folder):
    """a tar with four planes, cut into two parts in the middle"""
    planes = [
        {"icao": "800002", "t": "B738", "timestamp": START, "trace": [
            report(20.5, 28.6, 77.1),
            report(10.25, 28.566501, 77.103096, extra={"nic": 8, "nac_p": 9}),
            report(30, 28.6, 77.1, height="ground"),
            report(40, 28.6, 77.1, source="mlat"),
            report(50, 30.5665, 77.1031),  # 2 degrees north of Delhi, 222 km away
        ]},
        {"icao": "800001", "timestamp": START, "trace": [[1.5, 19.09, 72.87, None, None, None, 0, 0, None, "adsb_icao", None]]},
        {"icao": "~80003", "timestamp": START, "trace": [report(5, 28.6, 77.1)]},
        {"icao": "a00001", "timestamp": START, "trace": [report(5, 40.6, -73.8)]},
    ]
    whole = io.BytesIO()
    with tarfile.open(fileobj=whole, mode="w") as tar:
        for name, content in [("./notes.txt", b"nothing")] + [
                (f"./traces/00/trace_full_{p['icao']}.json", gzip.compress(json.dumps(p).encode())) for p in planes]:
            member = tarfile.TarInfo(name)
            member.size = len(content)
            tar.addfile(member, io.BytesIO(content))
    data = whole.getvalue()
    parts = [folder / "day.tar.aa", folder / "day.tar.ab"]
    parts[0].write_bytes(data[:700])
    parts[1].write_bytes(data[700:])
    return parts


def test_tiny_archive(tmp_path):
    table = fetch.to_table(fetch.read_archive(tiny_archive(tmp_path)))
    # START is 176204160000 in the file, so 1.5 seconds later is 176204160150
    assert table.to_pylist() == [
        {"icao": "800001", "type": "", "time": 176204160150, "lat": 1909000, "lon": 7287000, "height_ft": None,
         "speed_kt": None, "direction_deg": None, "gps_height_ft": None, "nic": -1, "nac_p": -1},
        {"icao": "800002", "type": "B738", "time": 176204161025, "lat": 2856650, "lon": 7710310, "height_ft": 35000,
         "speed_kt": 4481, "direction_deg": 1115, "gps_height_ft": 37125, "nic": 8, "nac_p": 9},
        {"icao": "800002", "type": "B738", "time": 176204162050, "lat": 2860000, "lon": 7710000, "height_ft": 35000,
         "speed_kt": 4481, "direction_deg": 1115, "gps_height_ft": 37125, "nic": -1, "nac_p": -1},
    ]


def test_skipped_part_of_the_world_is_outside_all_circles():
    # 150 km are 150 / 111.195 = 1.349 degrees north or south
    from distance import AIRPORTS, distance_km
    for lat, lon in AIRPORTS.values():
        assert fetch.SOUTH < lat - 1.349 and lat + 1.349 < fetch.NORTH
        assert distance_km(lat, lon, lat, fetch.WEST) > 150 and distance_km(lat, lon, lat, fetch.EAST) > 150


def test_links_for():
    releases = "https://x/v2025.11.03-a/3.tar.aa,https://x/v2025.11.03-a/3.tar.ab\nhttps://x/v2025.11.02-a/2.tar.aa,https://x/v2025.11.02-a/2.tar.ab\n"
    assert fetch.links_for("2025-11-02", releases) == ["https://x/v2025.11.02-a/2.tar.aa", "https://x/v2025.11.02-a/2.tar.ab"]
    with pytest.raises(SystemExit, match="no day 2025-11-04"):
        fetch.links_for("2025-11-04", releases)


@pytest.fixture
def breaking_server():
    """sends 1000 bytes, but the first answer breaks off after 400"""
    content = bytes(range(250)) * 4
    asked = []

    class Handler(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.send_response(200)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()

        def do_GET(self):
            asked.append(self.headers["Range"])
            rest = content[int(self.headers["Range"][6:-1]):]
            self.send_response(206)
            self.send_header("Content-Length", str(len(rest)))
            self.end_headers()
            self.wfile.write(rest[:400] if len(asked) == 1 else rest)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/day.tar.aa", content, asked
    server.shutdown()
    server.server_close()


def test_broken_download_continues(tmp_path, monkeypatch, breaking_server):
    monkeypatch.setattr(fetch, "WAIT_SECONDS", 0)
    link, content, asked = breaking_server
    fetch.download(link, tmp_path / "part")
    assert (tmp_path / "part").read_bytes() == content
    assert asked == ["bytes=0-", "bytes=400-"]
    fetch.download(link, tmp_path / "part")
    assert len(asked) == 2  # the file is complete, so nothing is asked again


def test_whole_run_deletes_the_download(tmp_path, monkeypatch):
    parts = tiny_archive(tmp_path)
    releases = tmp_path / "releases.txt"
    releases.write_text(",".join(f"https://x/v2025.11.02-a/{p.name}" for p in parts))
    monkeypatch.setattr(fetch, "LIST", releases.as_uri())
    monkeypatch.setattr(fetch, "download", lambda link, path: None)
    fetch.fetch("2025-11-02", tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["2025-11-02.parquet", "releases.txt"]
    assert pq.read_schema(tmp_path / "2025-11-02.parquet").equals(fetch.COLUMNS)
    with pytest.raises(SystemExit, match="already there"):
        fetch.fetch("2025-11-02", tmp_path)
