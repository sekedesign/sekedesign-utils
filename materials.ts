/**
 * materials.ts — embodied carbon factors for common engineering
 * materials (kg CO2e per kg, cradle-to-gate), plus comparison helpers.
 *
 * Factors are ballpark values in the spirit of the ICE Database —
 * good enough to rank options early in design, not for reporting.
 * Swap in supplier-specific EPD figures when you have them.
 */

export interface Material {
  name: string;
  /** Embodied carbon, kg CO2e per kg (cradle-to-gate). */
  factor: number;
  /** Typical recyclability at end-of-life, 0–1. */
  recyclable: number;
  notes?: string;
}

/** Approximate cradle-to-gate factors, kg CO2e/kg. */
export const MATERIALS: Record<string, Material> = {
  aluminium:        { name: "Aluminium (virgin)",     factor: 9.2,  recyclable: 0.95 },
  aluminiumRecycled:{ name: "Aluminium (recycled)",   factor: 2.3,  recyclable: 0.95 },
  steel:            { name: "Steel (virgin)",         factor: 2.0,  recyclable: 0.90 },
  steelRecycled:    { name: "Steel (recycled)",       factor: 0.42, recyclable: 0.90 },
  copper:           { name: "Copper (virgin)",        factor: 2.6,  recyclable: 0.95 },
  copperRecycled:   { name: "Copper (recycled)",      factor: 0.5,  recyclable: 0.95 },
  abs:              { name: "ABS",                    factor: 3.1,  recyclable: 0.30 },
  pp:               { name: "Polypropylene",          factor: 1.95, recyclable: 0.60 },
  hdpe:             { name: "HDPE",                   factor: 1.9,  recyclable: 0.70 },
  pet:              { name: "PET",                    factor: 3.0,  recyclable: 0.55 },
  pla:              { name: "PLA (virgin)",           factor: 1.8,  recyclable: 0.10, notes: "industrial composting only" },
  pa6:              { name: "Nylon 6",                factor: 7.5,  recyclable: 0.40 },
  pc:               { name: "Polycarbonate",          factor: 7.0,  recyclable: 0.30 },
  glass:            { name: "Glass",                  factor: 1.44, recyclable: 0.80 },
  cardboard:        { name: "Cardboard",              factor: 0.94, recyclable: 0.85 },
  softwood:         { name: "Softwood timber",        factor: 0.72, recyclable: 0.50 },
  concrete:         { name: "Concrete",               factor: 0.13, recyclable: 0.20 },
};

/** Embodied carbon of a part: mass (kg) × factor. */
export function embodiedCarbon(materialKey: string, massKg: number): number {
  const m = MATERIALS[materialKey];
  if (!m) throw new Error(`unknown material "${materialKey}"`);
  return m.factor * massKg;
}

/** Rank material keys by embodied carbon for a given mass. */
export function compareMaterials(massKg: number, keys = Object.keys(MATERIALS)) {
  return keys
    .map((k) => ({ key: k, ...MATERIALS[k], co2eKg: MATERIALS[k].factor * massKg }))
    .sort((a, b) => a.co2eKg - b.co2eKg);
}

/** Carbon saved by switching part material, kg CO2e per part. */
export function swapSaving(fromKey: string, toKey: string, massKg: number): number {
  return embodiedCarbon(fromKey, massKg) - embodiedCarbon(toKey, massKg);
}
