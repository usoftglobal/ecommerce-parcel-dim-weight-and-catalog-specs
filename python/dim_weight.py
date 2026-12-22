"""Zero-dependency US parcel dimensional-weight (DIM) & oversize surcharge calculator.

Covers published USPS, UPS, and FedEx dimensional weight rules and standard
Additional Handling / Large Package dimensional thresholds for US ecommerce shipping.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

CM_PER_INCH = 2.54
LB_PER_KG = 2.20462262185

CARRIER_DIVISORS = {
    "ups_retail": 139.0,
    "fedex_retail": 139.0,
    "ups_commercial": 166.0,
    "fedex_commercial": 166.0,
    "usps": 166.0,
}


@dataclass(frozen=True)
class ParcelQuote:
    carrier_tier: str
    actual_weight_lb: float
    dim_weight_lb: float
    billable_weight_lb: int
    length_in: float
    width_in: float
    height_in: float
    length_plus_girth_in: float
    cubic_inches: float
    surcharge_flags: tuple[str, ...]


def cm_to_in(cm: float) -> float:
    return cm / CM_PER_INCH


def kg_to_lb(kg: float) -> float:
    return kg * LB_PER_KG


def calculate_parcel_billable_weight(
    *,
    length_cm: float,
    width_cm: float,
    height_cm: float,
    actual_weight_kg: float,
    carrier_tier: str = "ups_retail",
) -> ParcelQuote:
    """Compute US carrier dimensional weight, billable weight (rounded up), and surcharge flags."""
    if carrier_tier not in CARRIER_DIVISORS:
        raise ValueError(f"Unsupported carrier_tier: {carrier_tier}")
    if min(length_cm, width_cm, height_cm, actual_weight_kg) <= 0:
        raise ValueError("All parcel dimensions and actual weight must be positive")

    dims_in = sorted((cm_to_in(length_cm), cm_to_in(width_cm), cm_to_in(height_cm)), reverse=True)
    longest, second, shortest = dims_in
    cubic_in = longest * second * shortest
    length_plus_girth = longest + 2.0 * (second + shortest)
    actual_lb = kg_to_lb(actual_weight_kg)

    divisor = CARRIER_DIVISORS[carrier_tier]
    # USPS applies DIM weight only when cubic volume exceeds 1 cubic foot (1,728 cu in)
    if carrier_tier == "usps" and cubic_in <= 1728.0:
        dim_lb = 0.0
    else:
        dim_lb = cubic_in / divisor

    billable_lb = max(1, math.ceil(max(actual_lb, dim_lb)))

    flags: list[str] = []
    if carrier_tier == "usps":
        if longest > 30.0:
            flags.append("usps_nonstandard_length_over_30in")
        elif longest > 22.0:
            flags.append("usps_nonstandard_length_over_22in")
        if cubic_in > 3456.0:
            flags.append("usps_nonstandard_volume_over_2cuft")
        if length_plus_girth > 130.0:
            flags.append("usps_exceeds_max_130in_length_plus_girth")
        elif length_plus_girth > 108.0:
            flags.append("usps_oversize_108_to_130in")
    else:
        # UPS / FedEx standard domestic parcel thresholds
        if length_plus_girth > 165.0 or longest > 108.0:
            flags.append("exceeds_parcel_limit_requires_ltl_freight")
        elif length_plus_girth > 130.0 or longest > 96.0:
            flags.append("large_package_oversize_surcharge")
        else:
            if longest > 48.0:
                flags.append("additional_handling_length_over_48in")
            if second > 30.0:
                flags.append("additional_handling_second_side_over_30in")
            if length_plus_girth > 105.0:
                flags.append("additional_handling_length_plus_girth_over_105in")
            if actual_lb > 50.0:
                flags.append("additional_handling_weight_over_50lb")

    return ParcelQuote(
        carrier_tier=carrier_tier,
        actual_weight_lb=round(actual_lb, 3),
        dim_weight_lb=round(dim_lb, 3),
        billable_weight_lb=billable_lb,
        length_in=round(longest, 2),
        width_in=round(second, 2),
        height_in=round(shortest, 2),
        length_plus_girth_in=round(length_plus_girth, 2),
        cubic_inches=round(cubic_in, 2),
        surcharge_flags=tuple(flags),
    )


def parse_dimensions_cm(spec: str) -> tuple[float, float, float]:
    """Parse 'LxWxH' cm strings such as '40x10x1' or '30x20x1'."""
    parts = [float(p.strip()) for p in spec.lower().replace("*", "x").split("x") if p.strip()]
    if len(parts) != 3:
        raise ValueError(f"Expected LxWxH dimension string, got: {spec!r}")
    return parts[0], parts[1], parts[2]
