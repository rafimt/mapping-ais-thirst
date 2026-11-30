// Data centre water estimate. All inputs are assumptions, shown to the viewer in the UI.
//
// litres/day = facility_MW x 1000 x 24 x utilisation / PUE x WUE
//   facility_MW : sourced figure if known (mw_sourced), else footprint_m2 x power density
//   utilisation : share of design power actually drawn
//   PUE         : facility energy / IT energy (WUE is defined per IT kWh)
//   WUE         : site litres consumed per IT kWh
//
// Sources for the defaults (see docs/water_estimation.md):
//   WUE 0.36 L/kWh  US average site WUE, LBNL 2024 US Data Center Energy Usage Report (verified in report text).
//   WUE 1.8  L/kWh  evaporative-cooled upper case; widely quoted industry figure, Equinix reports 1.63 for its
//                   evaporative sites and 1.07 portfolio-wide (2023).
//   WUE ~0   L/kWh  closed-loop / waterless cooling; techUK/EA survey of 73 English sites found 51% waterless.
//   Power density, utilisation, PUE are modelling assumptions, not published site data.

export const SCENARIOS = {
  low:     { label: "Low",     density_kw_m2: 1.0, utilisation: 0.5, pue: 1.5, wue: 0.1 },
  central: { label: "Central", density_kw_m2: 2.5, utilisation: 0.6, pue: 1.4, wue: 0.36 },
  high:    { label: "High",    density_kw_m2: 5.0, utilisation: 0.8, pue: 1.3, wue: 1.8 },
};

// Litres per day for one site under one scenario. `sourced` MW overrides footprint-based power.
// mw_basis "it" means the sourced MW is already IT load, so PUE is not applied.
export function litresPerDay({ footprint_m2 = 0, mw_sourced = null, mw_basis = "facility" }, s) {
  const mw = mw_sourced ?? (footprint_m2 * s.density_kw_m2) / 1000;
  const pue = mw_sourced != null && mw_basis === "it" ? 1 : s.pue;
  return (mw * 1000 * 24 * s.utilisation / pue) * s.wue;
}

export function estimateSite(props, scenarios = SCENARIOS) {
  const out = {};
  for (const k of ["low", "central", "high"]) out[k] = litresPerDay(props, scenarios[k]);
  return out;
}

// England per-person household use 2024-25: 136.5 L/person/day (Environment Agency, "Water resources 2024 to 2025").
export const PERSON_L_DAY = 136.5;

export function fmtLitres(l) {
  if (!isFinite(l)) return "n/a";
  if (l >= 1e6) return (l / 1e6).toFixed(l >= 1e7 ? 0 : 1) + " ML/day";
  if (l >= 1e3) return Math.round(l / 1e3) + " kL/day";
  return Math.round(l) + " L/day";
}
