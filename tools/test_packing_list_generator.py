#!/usr/bin/env python3
"""Tests for packing_list_generator. Run: python3 tools/test_packing_list_generator.py"""

import unittest

from packing_list_generator import parse_items, render_csv, render_markdown, summarise

SAMPLE = """mark,description,qty,unit_weight_kg,length_m,remarks
B1,Main beam,2,450.5,6.0,
C1,Column,4,320,4.5,Painted
PL1,Base plate,8,12.25,,
"""


class PackingListGeneratorTests(unittest.TestCase):
    def test_totals(self):
        summary = summarise(parse_items(SAMPLE))
        self.assertEqual(summary.total_pieces, 14)
        # 2*450.5 + 4*320 + 8*12.25 = 901 + 1280 + 98
        self.assertAlmostEqual(summary.total_weight_kg, 2279.0)
        self.assertAlmostEqual(summary.total_weight_tonnes, 2.279)
        self.assertEqual(summary.heaviest_line.mark, "C1")

    def test_markdown_contains_totals(self):
        text = render_markdown(summarise(parse_items(SAMPLE)), title="Load 1")
        self.assertIn("# Load 1", text)
        self.assertIn("2279.00 kg", text)
        self.assertIn("**Total pieces:** 14", text)

    def test_csv_total_row(self):
        text = render_csv(summarise(parse_items(SAMPLE)))
        self.assertIn("TOTAL,14,,2279.00", text)

    def test_blank_lines_are_tolerated(self):
        items = parse_items(SAMPLE + "\n\n")
        self.assertEqual(len(items), 3)

    def test_missing_column_rejected(self):
        with self.assertRaises(ValueError):
            parse_items("mark,qty\nB1,2\n")

    def test_bad_qty_rejected(self):
        with self.assertRaises(ValueError):
            parse_items("mark,description,qty,unit_weight_kg\nB1,Beam,0,10\n")
        with self.assertRaises(ValueError):
            parse_items("mark,description,qty,unit_weight_kg\nB1,Beam,1.5,10\n")

    def test_negative_weight_rejected(self):
        with self.assertRaises(ValueError):
            parse_items("mark,description,qty,unit_weight_kg\nB1,Beam,1,-10\n")

    def test_empty_mark_rejected(self):
        with self.assertRaises(ValueError):
            parse_items("mark,description,qty,unit_weight_kg\n,Beam,1,10\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
