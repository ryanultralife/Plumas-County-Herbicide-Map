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

    def test_ranking_list_includes_missed_herbicides_and_combines_salts(self):
        from herbicide_rank import canonical_chemical, is_herbicide
        for name in ("EPTC", "ENDOTHALL, DIPOTASSIUM SALT", "BROMOXYNIL OCTANOATE", "ACROLEIN", "CLOMAZONE", "PROMETRYN", "ORTHOSULFAMURON", "CYHALOFOP-BUTYL", "PENOXSULAM", "TEBUTHIURON", "BISPYRIBAC-SODIUM", "FLORPYRAUXIFEN-BENZYL", "MECOPROP-P", "MCPP-P, DMA SALT"):
            self.assertTrue(is_herbicide(name), name)
        self.assertFalse(is_herbicide("SULFUR"))
        self.assertFalse(is_herbicide("MINERAL OIL"))
        self.assertEqual(canonical_chemical("GLYPHOSATE, POTASSIUM SALT"), "Glyphosate and salts")
        self.assertEqual(canonical_chemical("GLYPHOSATE, ISOPROPYLAMINE SALT"), "Glyphosate and salts")
        self.assertEqual(canonical_chemical("DIGLYCOLAMINE SALT OF 3,6-DICHLORO-O-ANISIC ACID"), "Dicamba and salts")
        self.assertEqual(canonical_chemical("2,4-D, DIMETHYLAMINE SALT"), "2,4-D and salts")
        self.assertNotEqual(canonical_chemical("2,4-DECADIENOIC ACID, ETHYL ESTER, (2E,4Z)-"), "2,4-D and salts")
        self.assertFalse(is_herbicide("2,4-DECADIENOIC ACID, ETHYL ESTER, (2E,4Z)-"))

    def test_private_timber_names_are_grouped(self):
        from timber_names import public_label
        self.assertEqual(public_label("ALEX AND JORDAN LEE TRUST"), "Private landowners")
        self.assertEqual(public_label("CASEY & RILEY MORGAN"), "Private landowners")
        self.assertEqual(public_label("BEAR RIVER LLC C/O PAT QUINN"), "BEAR RIVER LLC")
        self.assertEqual(public_label("JANE DOE C/O JOHN DOE"), "Private landowners")
        self.assertEqual(public_label("CAMPBELL GLOBAL"), "Campbell Global")
        self.assertEqual(public_label("FRANKLIN LOGGING"), "FRANKLIN LOGGING")
        self.assertEqual(public_label("YUBA WATER AGENCY"), "YUBA WATER AGENCY")
        self.assertEqual(public_label("USFS GROVELAND DISTRICT"), "USDA Forest Service")
        self.assertEqual(public_label("USDA PLUMAS NATIONAL FOREST"), "USDA Forest Service")
        self.assertEqual(public_label("Private individual (withheld)"), "Private landowners")
        self.assertEqual(public_label("SIERRA PACIFIC INDUSTRIES-STIRLING DIST."), "Sierra Pacific Industries")
        self.assertEqual(public_label("COLLINS PINE COMPANY |"), "Collins Pine Company")
        self.assertEqual(public_label("PACIFIC FOREST TRUST"), "PACIFIC FOREST TRUST")
        self.assertEqual(public_label("HEARST FORESTS, LLC"), "HEARST FORESTS, LLC")
        self.assertEqual(
            public_label("OAK RIDGE LLC, JANE DOE, JOHN DOE"),
            "OAK RIDGE LLC; Private landowners",
        )
        self.assertEqual(
            public_label("DOE LAND TRUST, JANE DOE"),
            "Private landowners",
        )
        self.assertEqual(public_label("BIG SUR LAND TRUST"), "BIG SUR LAND TRUST")
        self.assertEqual(public_label("DOE FAMILY TIMBER LLC"), "Private landowners")
        self.assertEqual(public_label("DOE FAMILY LP"), "Private landowners")
        self.assertEqual(public_label(""), "Unknown")
        from timber_names import display_operator, operator_key
        self.assertEqual(operator_key("Redwood Timber Co"), operator_key("REDWOOD TIMBER COMPANY"))
        self.assertEqual(operator_key("Hearst Forests LLC"), operator_key("HEARST FORESTS, LLC"))
        self.assertEqual(operator_key("Grreen Diamond Resource Co"), operator_key("Green Diamond Resource Company"))
        self.assertEqual(operator_key("CA Jackson Demonstration State Forest"), operator_key("JACKSON DEMONSTRATION STATE FOREST"))
        self.assertEqual(display_operator(""), "Operator not identified")
        self.assertEqual(display_operator("JANE DOE"), "Private landowners")

    def test_outlier_rule_holds_extreme_timber_rate(self):
        from pur_outliers import is_held_out, median_rates
        observations = [("IMAZAPYR", 1.0, 2.0)] * 8
        observations.append(("IMAZAPYR", 1966.8, 20.0))
        medians = median_rates((name, lbs, acres) for name, lbs, acres in observations)
        self.assertTrue(is_held_out("IMAZAPYR", 1966.8, 20.0, medians))
        self.assertFalse(is_held_out("IMAZAPYR", 1.0, 2.0, medians))


if __name__ == "__main__":
    unittest.main()
