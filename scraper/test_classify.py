"""Run: python3 scraper/test_classify.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

CASES = [
    (dict(site="ORANGE"), ""),
    (dict(site="ORANGE (ALL OR UNSPEC)"), ""),
    (dict(activity="Invasives - Pesticide Application", project="BECKWOURTH RANGER DISTRICT TALL WHITETOP PROJECT"), ""),
    (dict(site="RANGELAND"), "rangeland"),
    (dict(site="PASTURELAND"), "rangeland"),
    (dict(project="SAN JOAQUIN II GRAZING ALLOTMENTS"), "rangeland"),
    (dict(site="FOREST, TIMBERLAND"), "forestry"),
    (dict(site="RIGHTS OF WAY"), "other"),
]
for kw, want in CASES:
    got = lib.classify(**kw)
    assert got == want, (kw, got, want)
print("ok", len(CASES))
