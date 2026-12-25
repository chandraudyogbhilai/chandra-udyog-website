"""Tests for the steel weight calculator. Run: python3 -m pytest tools/ -q
or simply: python3 tools/test_steel_weight_calculator.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from steel_weight_calculator import (
    angle_weight_kg,
    chs_weight_kg,
    plate_weight_kg,
    rhs_weight_kg,
    round_bar_weight_kg,
)


def approx(actual, expected, tol=0.05):
    assert abs(actual - expected) <= tol, f"{actual} != {expected}"


def test_plate_10mm_one_square_metre():
    # 1 m x 1000 mm x 10 mm plate = 78.5 kg
    approx(plate_weight_kg(1, 1000, 10), 78.5)


def test_round_bar_20mm():
    # 20 mm dia bar = 2.466 kg/m
    approx(round_bar_weight_kg(1, 20), 2.466)


def test_rhs_100x50x4():
    approx(rhs_weight_kg(1, 100, 50, 4), 8.95, tol=0.1)


def test_chs_114x4():
    approx(chs_weight_kg(1, 114.3, 4), 10.88, tol=0.1)


def test_angle_50x50x6():
    # Sharp-corner approx; standard table value is about 4.5 kg/m
    approx(angle_weight_kg(1, 50, 50, 6), 4.43, tol=0.1)


if __name__ == "__main__":
    test_plate_10mm_one_square_metre()
    test_round_bar_20mm()
    test_rhs_100x50x4()
    test_chs_114x4()
    test_angle_50x50x6()
    print("All tests passed.")
