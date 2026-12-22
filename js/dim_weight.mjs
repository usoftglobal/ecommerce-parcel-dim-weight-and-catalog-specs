export const CM_PER_INCH = 2.54;
export const LB_PER_KG = 2.20462262185;

export const CARRIER_DIVISORS = {
  ups_retail: 139,
  fedex_retail: 139,
  ups_commercial: 166,
  fedex_commercial: 166,
  usps: 166,
};

export function calculateParcelBillableWeight({
  lengthCm,
  widthCm,
  heightCm,
  actualWeightKg,
  carrierTier = "ups_retail",
}) {
  if (!(carrierTier in CARRIER_DIVISORS)) {
    throw new Error(`Unsupported carrierTier: ${carrierTier}`);
  }
  if (Math.min(lengthCm, widthCm, heightCm, actualWeightKg) <= 0) {
    throw new Error("All parcel dimensions and actual weight must be positive");
  }
  const [longest, second, shortest] = [lengthCm, widthCm, heightCm]
    .map((v) => v / CM_PER_INCH)
    .sort((a, b) => b - a);
  const cubicInches = longest * second * shortest;
  const lengthPlusGirthIn = longest + 2 * (second + shortest);
  const actualWeightLb = actualWeightKg * LB_PER_KG;
  const dimWeightLb =
    carrierTier === "usps" && cubicInches <= 1728
      ? 0
      : cubicInches / CARRIER_DIVISORS[carrierTier];
  const billableWeightLb = Math.max(1, Math.ceil(Math.max(actualWeightLb, dimWeightLb)));

  const surchargeFlags = [];
  if (carrierTier === "usps") {
    if (longest > 30) surchargeFlags.push("usps_nonstandard_length_over_30in");
    else if (longest > 22) surchargeFlags.push("usps_nonstandard_length_over_22in");
    if (cubicInches > 3456) surchargeFlags.push("usps_nonstandard_volume_over_2cuft");
    if (lengthPlusGirthIn > 130) surchargeFlags.push("usps_exceeds_max_130in_length_plus_girth");
    else if (lengthPlusGirthIn > 108) surchargeFlags.push("usps_oversize_108_to_130in");
  } else {
    if (lengthPlusGirthIn > 165 || longest > 108) {
      surchargeFlags.push("exceeds_parcel_limit_requires_ltl_freight");
    } else if (lengthPlusGirthIn > 130 || longest > 96) {
      surchargeFlags.push("large_package_oversize_surcharge");
    } else {
      if (longest > 48) surchargeFlags.push("additional_handling_length_over_48in");
      if (second > 30) surchargeFlags.push("additional_handling_second_side_over_30in");
      if (lengthPlusGirthIn > 105) surchargeFlags.push("additional_handling_length_plus_girth_over_105in");
      if (actualWeightLb > 50) surchargeFlags.push("additional_handling_weight_over_50lb");
    }
  }

  return {
    carrierTier,
    actualWeightLb: Number(actualWeightLb.toFixed(3)),
    dimWeightLb: Number(dimWeightLb.toFixed(3)),
    billableWeightLb,
    lengthIn: Number(longest.toFixed(2)),
    widthIn: Number(second.toFixed(2)),
    heightIn: Number(shortest.toFixed(2)),
    lengthPlusGirthIn: Number(lengthPlusGirthIn.toFixed(2)),
    cubicInches: Number(cubicInches.toFixed(2)),
    surchargeFlags,
  };
}
