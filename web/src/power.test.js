import test from "node:test";
import assert from "node:assert/strict";
import { radiusForMw, NO_MW_RADIUS } from "./power.js";

test("circle area is proportional to MW", () => {
  assert.ok(Math.abs(radiusForMw(4) / radiusForMw(1) - 2) < 1e-9); // 4x the MW, 2x the radius, 4x the area
  assert.ok(radiusForMw(88) > radiusForMw(18) && radiusForMw(18) > radiusForMw(2));
});

test("tiny sites keep a visible minimum and sites with no MW use the fixed marker", () => {
  assert.equal(radiusForMw(0.1), 4);
  assert.equal(NO_MW_RADIUS, 5);
});
