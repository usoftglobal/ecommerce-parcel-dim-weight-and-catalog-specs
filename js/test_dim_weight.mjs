import assert from "node:assert/strict";
import { calculateParcelBillableWeight } from "./dim_weight.mjs";

const light = calculateParcelBillableWeight({
  lengthCm: 30,
  widthCm: 20,
  heightCm: 1,
  actualWeightKg: 0.1,
  carrierTier: "usps",
});
assert.equal(light.dimWeightLb, 0);
assert.equal(light.billableWeightLb, 1);
assert.deepEqual(light.surchargeFlags, []);

const patio = calculateParcelBillableWeight({
  lengthCm: 130,
  widthCm: 80,
  heightCm: 40,
  actualWeightKg: 12,
  carrierTier: "ups_retail",
});
assert.ok(patio.dimWeightLb > patio.actualWeightLb);
assert.ok(patio.surchargeFlags.includes("large_package_oversize_surcharge"));

const cabinet = calculateParcelBillableWeight({
  lengthCm: 125,
  widthCm: 45,
  heightCm: 25,
  actualWeightKg: 8,
  carrierTier: "fedex_commercial",
});
assert.ok(cabinet.surchargeFlags.includes("additional_handling_length_over_48in"));
assert.ok(!cabinet.surchargeFlags.includes("large_package_oversize_surcharge"));

console.log("JS tests passed (3/3)");
