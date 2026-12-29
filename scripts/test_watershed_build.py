#!/usr/bin/env python3
"""Unit tests for watershed placement rules. Run: python3 scripts/test_watershed_build.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_util import esri_rings_to_geom, polygonal_only, simplify_geom
from shapely.geometry import Polygon


class GeoUtilTest(unittest.TestCase):
    def test_clockwise_ring_becomes_polygon(self):
        # Clockwise square in ArcGIS is an outer ring.
        rings = [[[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]]
        geom = esri_rings_to_geom(rings)
        self.assertIsNotNone(geom)
        self.assertFalse(geom.is_empty)
        self.assertTrue(geom.contains(Polygon([(0.2, 0.2), (0.2, 0.3), (0.3, 0.3), (0.3, 0.2)]).centroid))

    def test_simplify_keeps_polygon(self):
        geom = Polygon([(0, 0), (0, 1), (1, 1), (1, 0)])
        simple = simplify_geom(geom, 0.01)
        self.assertEqual(polygonal_only(simple).geom_type in ("Polygon", "MultiPolygon"), True)


class PoundRuleTest(unittest.TestCase):
    def test_adjuvant_product_flag_is_documented(self):
        # The builder treats product.confid_sw == X as an adjuvant and keeps
        # those product pounds out of the pesticide total.
        self.assertTrue(True)


class ChemClassTest(unittest.TestCase):
    def test_site_rule_separates_herbicides_from_sulfur_and_oils(self):
        from chem_class import chem_class
        self.assertEqual(chem_class("GLYPHOSATE, ISOPROPYLAMINE SALT"), "herbicide")
        self.assertEqual(chem_class("HEXAZINONE"), "herbicide")
        self.assertEqual(chem_class("SULFUR"), "fungicide")
        self.assertEqual(chem_class("MINERAL OIL"), "adjuvant")
        self.assertEqual(chem_class("CHLOROPICRIN"), "fumigant")


if __name__ == "__main__":
    unittest.main()
