"""
bom.py — embodied-carbon roll-up from a bill of materials CSV.

CSV columns: part, material, mass_kg  (header row required,
extra columns ignored). Material names match the factor table
below — extend it or load your own factors CSV with --factors.

Usage:
    python bom.py product-bom.csv
    python bom.py product-bom.csv --factors my-factors.csv

my-factors.csv columns: material, factor   (kg CO2e per kg)
"""

from __future__ import annotations

import argparse
import csv
import sys

# Ballpark cradle-to-gate factors, kg CO2e/kg — same source family
# as materials.ts. Override with --factors for EPD figures.
DEFAULT_FACTORS = {
    "aluminium": 9.2, "aluminium-recycled": 2.3,
    "steel": 2.0, "steel-recycled": 0.42,
    "copper": 2.6, "copper-recycled": 0.5,
    "abs": 3.1, "pp": 1.95, "hdpe": 1.9, "pet": 3.0,
    "pla": 1.8, "pa6": 7.5, "pc": 7.0,
    "glass": 1.44, "cardboard": 0.94,
    "softwood": 0.72, "concrete": 0.13,
}


def load_factors(path: str | None) -> dict[str, float]:
    factors = dict(DEFAULT_FACTORS)
    if path:
        with open(path, newline="") as fh:
            for row in csv.DictReader(fh):
                factors[row["material"].strip().lower()] = float(row["factor"])
    return factors


def rollup(bom_path: str, factors: dict[str, float]):
    rows, unknown, total = [], set(), 0.0
    with open(bom_path, newline="") as fh:
        for row in csv.DictReader(fh):
            material = row["material"].strip().lower()
            mass = float(row["mass_kg"])
            factor = factors.get(material)
            if factor is None:
                unknown.add(material)
                co2e = 0.0
            else:
                co2e = factor * mass
                total += co2e
            rows.append((row["part"], material, mass, co2e))
    return rows, unknown, total


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bom", help="BOM CSV: part, material, mass_kg")
    ap.add_argument("--factors", help="optional factors CSV: material, factor")
    args = ap.parse_args()

    factors = load_factors(args.factors)
    rows, unknown, total = rollup(args.bom, factors)

    print(f"{'part':<24} {'material':<22} {'kg':>8} {'kg CO2e':>9}")
    for part, material, mass, co2e in rows:
        flag = " *" if material in unknown else ""
        print(f"{part:<24} {material:<22} {mass:>8.3f} {co2e:>9.3f}{flag}")
    print(f"{'TOTAL':<24} {'':<22} {'':<8} {total:>9.3f}")

    if unknown:
        print(f"\n* no factor for: {', '.join(sorted(unknown))} — "
              f"excluded from total", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
