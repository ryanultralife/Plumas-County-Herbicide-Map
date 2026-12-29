"""PUR collapse tests. Run: python3 scraper/test_pur.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources"))
import pur


def test_keeps_largest_ai_not_last_or_product_weight():
    rows = [
        {"use_no": "1", "chem_code": "10", "lbs_chm_used": "2.0", "lbs_prd_used": "50"},
        {"use_no": "1", "chem_code": "20", "lbs_chm_used": "8.5", "lbs_prd_used": "50"},
        {"use_no": "1", "chem_code": "30", "lbs_chm_used": "1.0", "lbs_prd_used": "50"},
    ]
    got = pur.collapse_applications(rows)
    assert len(got) == 1
    assert got[0]["chem_code"] == "20"
    assert got[0]["lbs_chm_used"] == "8.5"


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


def test_adjuvant_does_not_outrank_real_ai():
    rows = [
        {"use_no": "4", "chem_code": "0", "lbs_chm_used": "99", "lbs_prd_used": "99"},
        {"use_no": "4", "chem_code": "50", "lbs_chm_used": "3.2", "lbs_prd_used": "99"},
    ]
    got = pur.collapse_applications(rows)
    assert len(got) == 1
    assert got[0]["chem_code"] == "50"


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("ok", fn.__name__)
    print("ok", len(tests))
