"""Hold out extreme timberland PUR records.

Rule, applied to site code 30000 in every year:
a chemical line is held out when the treated area is at least 1 acre,
the chemical amount is at least 50 lb, the chemical has at least 8
timberland rates in 2020-2025, and lb/acre is more than 50 times that
chemical's median timberland lb/acre.

No corrected value is guessed. Held-out pounds are removed from timberland
and watershed totals and listed in the flagged-records file.
"""
from __future__ import annotations

import statistics

MIN_ACRES = 1.0
MIN_LBS = 50.0
MIN_OBS = 8
MULTIPLIER = 50.0


def median_rates(observations):
    """observations: iterable of (chemical, lbs, acres)."""
    buckets = {}
    for chemical, lbs, acres in observations:
        if acres is None or acres < MIN_ACRES or lbs is None or lbs <= 0:
            continue
        buckets.setdefault(chemical, []).append(lbs / acres)
    medians = {}
    for chemical, rates in buckets.items():
        if len(rates) >= MIN_OBS:
            medians[chemical] = statistics.median(rates)
    return medians


def is_held_out(chemical, lbs, acres, medians):
    if acres is None or acres < MIN_ACRES or lbs is None or lbs < MIN_LBS:
        return False
    median = medians.get(chemical)
    if not median or median <= 0:
        return False
    return (lbs / acres) > (MULTIPLIER * median)


def rule_text():
    return (
        "Timberland records (site 30000) are held out when the treated area is "
        "at least 1 acre, the chemical amount is at least 50 lb, and the "
        "chemical's lb/acre is more than 50 times that chemical's median "
        "timberland lb/acre across 2020-2025. The median uses chemicals with "
        "at least 8 qualifying timberland rates. Held-out pounds are removed "
        "from totals. No corrected amount is substituted."
    )
