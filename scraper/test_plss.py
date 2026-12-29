"""PLSS placement tests. Run: python3 scraper/test_plss.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from build_cdpr_plss_centroids import assemble

# True CDPR CEN_LAT84 / CEN_LONG84 values from the committed table.
TRUE = {
    "04M21N02E01": (39.70496, -121.702893),
    "11M20N03W12": (39.603896, -122.146848),
    "10M14S22E05": (36.743024, -119.6013),
    "43M10S03E24": (37.049454, -121.59186),
    "37S11S03W06": (33.248795, -117.235652),
    "12H04S02E34": (40.0683, -123.942038),
}


def hav_km(a, b):
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371 * math.asin(min(1, math.sqrt(h)))


def parts(key):
    return key[0:2], key[2], key[3:5], key[5], key[6:8], key[8], key[9:11]


def test_table_size_and_nonspecial():
    table = lib.plss_table()
    assert len(table) == 163821, len(table)
    assert "01BAY/DELTA" in table
    assert "13SALTONSEA" in table
    lat, lon, src = lib.co_mtrs_centroid("01BAY/DELTA")
    assert src == "cdpr"
    assert (round(lat, 6), round(lon, 6)) == (round(table["01BAY/DELTA"][0], 6),
                                              round(table["01BAY/DELTA"][1], 6))


def test_true_centroids():
    for key, want in TRUE.items():
        got = lib.co_mtrs_centroid(key)
        assert got[2] == "cdpr", (key, got)
        assert abs(got[0] - want[0]) < 1e-9 and abs(got[1] - want[1]) < 1e-9, (key, got, want)
        county, mer, twp, td, rng, rd, sec = parts(key)
        got2 = lib.plss_centroid(county, mer, twp, td, rng, rd, sec)
        assert got2 == got, (key, got2, got)
        # county name works too
        name = {"04": "Butte", "11": "Glenn", "10": "Fresno", "43": "Santa Clara",
                "37": "San Diego", "12": "Humboldt"}[county]
        got3 = lib.plss_centroid(name, mer, twp, td, rng, rd, sec)
        assert got3[2] == "cdpr" and got3[0] == got[0]


def test_approx_is_flagged_fallback():
    # Butte sections that CDPR does not publish still get a flagged approximation.
    lat, lon, src = lib.plss_centroid("04", "M", "18", "N", "01", "E", "06")
    assert src == "approx", src
    assert lat is not None and lon is not None
    # A key the table does hold must not use the approximation.
    lat, lon, src = lib.plss_centroid("04", "M", "21", "N", "02", "E", "01")
    assert src == "cdpr"
    approx = lib.comtrs_centroid("M", "21", "N", "02", "E", "01")
    assert (lat, lon) != approx


def test_south_west_not_mirrored():
    # Old code negated the whole SW-corner distance for S townships and W ranges.
    key = "37S11S03W06"
    true = TRUE[key]
    county, mer, twp, td, rng, rd, sec = parts(key)
    approx = lib.comtrs_centroid(mer, twp, td, rng, rd, sec)
    assert hav_km(true, approx) < 3.0, (approx, hav_km(true, approx))
    # The old bug negated the whole SW-corner distance for S townships and W ranges.
    e_mi, n_mi = lib._section_offset(sec)
    north_mi = -(((int(twp) - 1) * 6) + n_mi)
    east_mi = -(((int(rng) - 1) * 6) + e_mi)
    blat, blon = lib.MERIDIANS["S"]
    mirrored_lat = blat + north_mi / 69.0
    mirrored_lon = blon + east_mi / (69.0 * math.cos(math.radians(mirrored_lat)))
    assert hav_km(true, (mirrored_lat, mirrored_lon)) > hav_km(true, approx) + 2.0


def test_humboldt_fallback_near_table():
    key = "12H04S02E34"
    true = TRUE[key]
    approx = lib.comtrs_centroid("H", "04", "S", "02", "E", "34")
    assert hav_km(true, approx) < 3.0, hav_km(true, approx)


def test_duplicate_and_nonstandard_assemble():
    rows, extras = assemble([
        {"co_mtrs": "21BAY/DELTA", "cen_lat84": "37.85737533", "cen_lon84": "-122.42000564"},
        {"co_mtrs": "21BAY/DELTA", "cen_lat84": "37.99208137", "cen_lon84": "-122.44775655"},
        {"co_mtrs": "21M03N10W26", "cen_lat84": "38.08123076", "cen_lon84": "-122.93716220"},
        {"co_mtrs": "21M03N10W26", "cen_lat84": "38.07507945", "cen_lon84": "-122.92678466"},
        {"co_mtrs": "04M21N02E01", "cen_lat84": "39.704960", "cen_lon84": "-121.702893"},
    ])
    assert extras == 2
    table = {k: (lat, lon) for k, lat, lon in rows}
    assert table["21BAY/DELTA"] == (37.857375, -122.420006)
    assert table["21M03N10W26"] == (38.081231, -122.937162)
    assert table["04M21N02E01"] == (39.70496, -121.702893)
    assert [k for k, _, _ in rows] == sorted(table)


def test_fractional_section_from_table():
    lat, lon, src = lib.co_mtrs_centroid("13S14S18E37")
    assert src == "cdpr"
    assert lat is not None


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("ok", fn.__name__)
    print("ok", len(tests))
