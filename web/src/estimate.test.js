import test from "node:test";
import assert from "node:assert/strict";
import { SCENARIOS, litresPerDay, estimateSite } from "./estimate.js";

test("sourced MW overrides footprint", () => {
  const s = SCENARIOS.central;
  // 10 MW x 24h x 0.6 / 1.4 x 0.36 L/kWh
  const expect = 10 * 1000 * 24 * 0.6 / 1.4 * 0.36;
  assert.ok(Math.abs(litresPerDay({ mw_sourced: 10, footprint_m2: 99999 }, s) - expect) < 1e-6);
});

test("footprint path and ordering low < central < high", () => {
  const e = estimateSite({ footprint_m2: 8000 });
  assert.ok(e.low < e.central && e.central < e.high);
  assert.equal(litresPerDay({ footprint_m2: 0 }, SCENARIOS.high), 0);
});

test("IT-basis MW skips PUE", () => {
  const s = SCENARIOS.central;
  assert.ok(Math.abs(litresPerDay({ mw_sourced: 10, mw_basis: "it" }, s) - 10 * 1000 * 24 * 0.6 * 0.36) < 1e-6);
});
