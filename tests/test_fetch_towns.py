from fetch_towns import towns_near_delhi


def line(number, name, lat, kind="PPL"):
    """a line of the GeoNames table with 19 columns, on the longitude of Delhi airport"""
    columns = [number, name, name, "", str(lat), "77.1031", "P", kind, "IN", "", "", "", "", "", "9000", "", "", "", "2026-01-01"]
    return "\t".join(columns) + "\n"


def test_only_towns_within_150_km():
    # Delhi airport is at 28.5665. 1.348 degrees are 149.9 km and 1.350 degrees are 150.1 km
    lines = [line("1", "Near", 29.9145), line("2", "Far", 29.9165), line("3", "Part of Delhi", 28.6, kind="PPLX")]
    assert towns_near_delhi(lines) == [["Near", "29.9145", "77.1031", "9000", "1"]]
