#!/usr/bin/env python3
"""Steel weight calculator for common structural fabrication sections.

Maintained by Chandra Udyog, Bhilai. All dimensions are in millimetres,
lengths in metres, density in kg/m3 (default 7850 for mild steel).
Results are theoretical weights for estimation and dispatch planning;
always verify against the applicable standard / mill test certificate
before billing.
"""

import argparse
import math

DENSITY = 7850.0  # kg/m3, mild steel


def plate_weight_kg(length_m, width_mm, thickness_mm, qty=1, density=DENSITY):
    return length_m * (width_mm / 1000) * (thickness_mm / 1000) * density * qty


def round_bar_weight_kg(length_m, diameter_mm, qty=1, density=DENSITY):
    area_m2 = math.pi / 4 * (diameter_mm / 1000) ** 2
    return area_m2 * length_m * density * qty


def square_bar_weight_kg(length_m, side_mm, qty=1, density=DENSITY):
    return (side_mm / 1000) ** 2 * length_m * density * qty


def rhs_weight_kg(length_m, height_mm, width_mm, thickness_mm, qty=1, density=DENSITY):
    """Rectangular / square hollow section, sharp-corner approximation."""
    outer = height_mm * width_mm
    inner = (height_mm - 2 * thickness_mm) * (width_mm - 2 * thickness_mm)
    area_m2 = (outer - inner) / 1e6
    return area_m2 * length_m * density * qty


def chs_weight_kg(length_m, outer_diameter_mm, thickness_mm, qty=1, density=DENSITY):
    """Circular hollow section / pipe."""
    inner_mm = outer_diameter_mm - 2 * thickness_mm
    area_m2 = math.pi / 4 * ((outer_diameter_mm / 1000) ** 2 - (inner_mm / 1000) ** 2)
    return area_m2 * length_m * density * qty


def angle_weight_kg(length_m, leg1_mm, leg2_mm, thickness_mm, qty=1, density=DENSITY):
    """Equal/unequal angle, sharp-corner approximation (fillet ignored)."""
    area_mm2 = thickness_mm * (leg1_mm + leg2_mm - thickness_mm)
    return area_mm2 / 1e6 * length_m * density * qty


def kg_per_metre(weight_kg, length_m, qty=1):
    return weight_kg / (length_m * qty)


def main():
    parser = argparse.ArgumentParser(description="Theoretical steel weight calculator")
    sub = parser.add_subparsers(dest="section", required=True)

    p = sub.add_parser("plate")
    p.add_argument("--length", type=float, required=True, help="metres")
    p.add_argument("--width", type=float, required=True, help="mm")
    p.add_argument("--thickness", type=float, required=True, help="mm")
    p.add_argument("--qty", type=int, default=1)

    p = sub.add_parser("round")
    p.add_argument("--length", type=float, required=True)
    p.add_argument("--diameter", type=float, required=True, help="mm")
    p.add_argument("--qty", type=int, default=1)

    p = sub.add_parser("rhs")
    p.add_argument("--length", type=float, required=True)
    p.add_argument("--height", type=float, required=True, help="mm")
    p.add_argument("--width", type=float, required=True, help="mm")
    p.add_argument("--thickness", type=float, required=True, help="mm")
    p.add_argument("--qty", type=int, default=1)

    p = sub.add_parser("chs")
    p.add_argument("--length", type=float, required=True)
    p.add_argument("--diameter", type=float, required=True, help="outer diameter, mm")
    p.add_argument("--thickness", type=float, required=True, help="mm")
    p.add_argument("--qty", type=int, default=1)

    p = sub.add_parser("angle")
    p.add_argument("--length", type=float, required=True)
    p.add_argument("--leg1", type=float, required=True, help="mm")
    p.add_argument("--leg2", type=float, required=True, help="mm")
    p.add_argument("--thickness", type=float, required=True, help="mm")
    p.add_argument("--qty", type=int, default=1)

    args = parser.parse_args()

    if args.section == "plate":
        weight = plate_weight_kg(args.length, args.width, args.thickness, args.qty)
    elif args.section == "round":
        weight = round_bar_weight_kg(args.length, args.diameter, args.qty)
    elif args.section == "rhs":
        weight = rhs_weight_kg(args.length, args.height, args.width, args.thickness, args.qty)
    elif args.section == "chs":
        weight = chs_weight_kg(args.length, args.diameter, args.thickness, args.qty)
    elif args.section == "angle":
        weight = angle_weight_kg(args.length, args.leg1, args.leg2, args.thickness, args.qty)

    print(f"Total theoretical weight: {weight:.2f} kg")
    print(f"Weight per metre (each):  {kg_per_metre(weight, args.length, args.qty):.2f} kg/m")


if __name__ == "__main__":
    main()
