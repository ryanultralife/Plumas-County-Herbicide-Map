"""PUR pound-rule tests. Run: python3 scraper/test_pur.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources"))
import pur
import pur_pounds


def test_sums_all_ai_and_keeps_heaviest_name():
    rows = [
        {"use_no": "1", "chem_code": "10", "chemname": "A", "lbs_chm_used": "2.0", "lbs_prd_used": "50"},
        {"use_no": "1", "chem_code": "20", "chemname": "B", "lbs_chm_used": "8.5", "lbs_prd_used": "50"},
        {"use_no": "1", "chem_code": "30", "chemname": "C", "lbs_chm_used": "1.0", "lbs_prd_used": "50"},
    ]
    got = pur.collapse_applications(rows)
    assert len(got) == 1
    assert got[0]["chem_code"] == "20"
    assert got[0]["chemname"] == "B"
    assert abs(float(got[0]["lbs_chm_used"]) - 11.5) < 1e-9


def test_duplicate_identical_ai_line_does_not_inflate_sum():
    rows = [
        {"use_no": "1", "chem_code": "20", "chemname": "B", "lbs_chm_used": "8.5"},
        {"use_no": "1", "chem_code": "20", "chemname": "B", "lbs_chm_used": "8.5"},
        {"use_no": "1", "chem_code": "10", "chemname": "A", "lbs_chm_used": "2.0"},
    ]
    got = pur.collapse_applications(rows)
    assert abs(float(got[0]["lbs_chm_used"]) - 10.5) < 1e-9


def test_adjuvant_blank_and_no_product_weight():
    rows = [
        {"use_no": "2", "chem_code": "0", "lbs_chm_used": "", "lbs_prd_used": "12"},
        {"use_no": "3", "chem_code": "", "lbs_chm_used": "", "lbs_prd_used": "9"},
    ]
    got = {r["use_no"]: r for r in pur.collapse_applications(rows)}
    assert got["2"]["chem_code"] == ""
    assert got["2"]["lbs_chm_used"] == ""
    assert got["3"]["lbs_chm_used"] == ""
    assert pur._ai_lbs({"lbs_prd_used": "9"}) is None


def test_adjuvant_does_not_add_to_real_ai_sum():
    rows = [
        {"use_no": "4", "chem_code": "0", "chemname": "ADJUVANT", "lbs_chm_used": "99", "lbs_prd_used": "99"},
        {"use_no": "4", "chem_code": "50", "chemname": "GLYPHOSATE", "lbs_chm_used": "3.2", "lbs_prd_used": "99"},
    ]
    got = pur.collapse_applications(rows)
    assert len(got) == 1
    assert got[0]["chem_code"] == "50"
    assert abs(float(got[0]["lbs_chm_used"]) - 3.2) < 1e-9


def test_product_grain_sums_percents():
    ai, lbs = pur_pounds.product_ai_pounds(10.0, [
        ("1", "HEAVY", 40),
        ("2", "LIGHT", 10),
        ("1", "HEAVY", 40),  # duplicate identical percent line
        ("0", "INERT", 50),
    ])
    assert ai == "HEAVY"
    assert abs(lbs - 5.0) < 1e-9


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("ok", fn.__name__)
    print("ok", len(tests))
