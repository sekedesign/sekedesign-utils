/**
 * packaging.mjs — packaging efficiency checks: fill ratio, void
 * volume, material intensity, and courier dimensional weight.
 *
 * Oversized boxes cost material and freight emissions — a few
 * percent of fill ratio is real money and real CO2e at volume.
 */

/** Outer vs inner box efficiency, all dims in mm, masses in grams. */
export function packagingReport({
  product: p,          // { l, w, h, massG } — product envelope
  box: b,              // { l, w, h, massG } — empty shipping box
  voidFillG = 0,       // filler mass added
  dimFactor = 5000,    // cm³ per kg dimensional-weight divisor (air couriers ~5000)
}) {
  const productVol = p.l * p.w * p.h;
  const boxVol = b.l * b.w * b.h;
  const fillRatio = productVol / boxVol;
  const voidVolL = (boxVol - productVol) / 1e6;
  const packagingG = b.massG + voidFillG;
  const dimWeightKg = (b.l / 10) * (b.w / 10) * (b.h / 10) / dimFactor;
  const chargeableKg = Math.max(dimWeightKg, (p.massG + packagingG) / 1000);

  return {
    fillRatio,                       // 0–1, higher is better
    voidVolumeL: voidVolL,           // litres of shipped air
    packagingG,
    materialIntensity: packagingG / p.massG,  // g packaging per g product
    dimWeightKg,
    chargeableKg,
    wastedSpace: 1 - fillRatio,
  };
}

/** Simple verdict — flag boxes that are mostly air or heavy wrapping. */
export function verdict(report) {
  const flags = [];
  if (report.fillRatio < 0.4) flags.push("mostly air — resize the box");
  else if (report.fillRatio < 0.6) flags.push("loose fit — consider a smaller size");
  if (report.materialIntensity > 0.3) flags.push("packaging is >30% of shipped mass");
  if (report.dimWeightKg > report.chargeableKg * 0.9 && report.dimWeightKg > 0.5)
    flags.push("paying dimensional weight — volume, not mass, sets the rate");
  return flags.length ? flags : ["ok"];
}
