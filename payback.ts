/**
 * payback.ts — environmental payback for a design change.
 *
 * A greener option often carries an up-front impact (e.g. recycled
 * tooling, denser packaging line changes) that is "paid back" by
 * lower impact per unit or per year in use. Both figures here are
 * in CO2e or kWh — deliberately no currency: cost quoting is a
 * commercial decision, not an engineering constant.
 */

export interface PaybackInput {
  /** Extra embodied impact of the new option, up front. */
  upfrontImpact: number;
  /** Impact saved per unit shipped, or per year in use. */
  savingPerPeriod: number;
  unit: "kgCO2e" | "kWh";
}

/** Periods until the new option breaks even. Infinity if never. */
export function paybackPeriods({ upfrontImpact, savingPerPeriod }: PaybackInput): number {
  if (savingPerPeriod <= 0) return Infinity;
  return upfrontImpact / savingPerPeriod;
}

/**
 * Net position after n periods — positive means the switch has
 * already saved more than it cost up front.
 */
export function netSaving(input: PaybackInput, periods: number): number {
  return input.savingPerPeriod * periods - input.upfrontImpact;
}

/** Is the switch worth it within `horizon` periods? */
export function worthIt(input: PaybackInput, horizon: number): boolean {
  return netSaving(input, horizon) > 0;
}
