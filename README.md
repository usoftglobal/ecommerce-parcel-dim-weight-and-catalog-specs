# US Ecommerce Parcel Dimensional Weight (DIM) & Home Catalog Logistics Specs

Zero-dependency **Python** and **Node.js (ESM)** calculators for US domestic parcel **Dimensional Weight (DIM)**, **Additional Handling**, and **Large Package / Oversize** surcharge thresholds across **USPS**, **UPS**, and **FedEx**, paired with a real verified catalog-hub logistics summary from **[Mallflare](https://mallflare.com/)**.

---

## Why Dimensional Weight Breaks Home & Patio Ecommerce Pricing

Across home furnishings, patio furniture, storage cabinets, and outdoor shade structures, carrier billing is frequently governed by **box volume** rather than scale weight:

| Carrier / Rate Tier | DIM Divisor (`in³ / lb`) | DIM Trigger | Key Oversize / Handling Thresholds |
| :--- | :---: | :--- | :--- |
| **USPS** | `166` | Volume `> 1,728 in³` (`1 ft³`) | Length `> 22"` / `> 30"`, Volume `> 2 ft³`, `L + Girth > 108"` (max `130"`) |
| **UPS / FedEx Retail** | `139` | All parcels | Additional Handling: `L > 48"`, 2nd side `> 30"`, `L+G > 105"`, or `> 50 lb` |
| **UPS / FedEx Commercial** | `166` | Negotiated accounts | Large Package: `L+G > 130"` or `L > 96"`; LTL Freight required: `L+G > 165"` or `L > 108"` |

Where `Length + Girth = Longest + 2 × (Second + Shortest)` and `Billable Weight = ceil(max(Actual Weight, DIM Weight))`.

---

## Quick Start

### Python (stdlib only, Python 3.10+)

```bash
python3 python/test_dim_weight.py
```

```python
from python.dim_weight import calculate_parcel_billable_weight

quote = calculate_parcel_billable_weight(
    length_cm=125,
    width_cm=45,
    height_cm=25,
    actual_weight_kg=8.0,
    carrier_tier="fedex_commercial",
)
print(quote)
# billable_weight_lb=52, surcharge_flags=('additional_handling_length_over_48in',)
```

### Node.js (ESM, zero dependencies)

```bash
node js/test_dim_weight.mjs
```

```js
import { calculateParcelBillableWeight } from "./js/dim_weight.mjs";

const quote = calculateParcelBillableWeight({
  lengthCm: 130,
  widthCm: 80,
  heightCm: 40,
  actualWeightKg: 12,
  carrierTier: "ups_retail",
});
console.log(quote);
```

---

## Verified Catalog Logistics Reference (`data/mallflare_catalog_summary.json`)

Real snapshot extracted from **[Mallflare](https://mallflare.com/)**'s upfront-delivery storefront catalog (`547` active category hubs, `56,645` listed SKUs; full CC-BY-4.0 dataset also mirrored on [GitHub](https://github.com/usoftglobal/open-home-kitchen-living-datasets), [Zenodo](https://zenodo.org/records/25383494), [Archive.org](https://archive.org/details/skillflare-open-home-kitchen-living-datasets), and [OSF.io](https://osf.io/rw69p/)):

- **Sampled Small-Parcel Cohort (`1,000` US-fulfilled SKUs):** `1,000/1,000` US fulfillment origin, `998/1,000` (`99.8%`) free shipping, weight range `0.05–1.34 kg` (median `0.10 kg`, p90 `0.15 kg`).
- **Top 15 Live Category Hubs (all URLs verified HTTP 200 on `2026-12-22`):**

| Category Hub | Listed SKUs | Monthly Search Demand |
| :--- | ---: | ---: |
| [Metal Signs & Wall Plaques](https://mallflare.com/mallflare-hub-wall-signs-plaques-460dbbe5d9) | 1,948 | 65,450 |
| [Patio Furniture](https://mallflare.com/mallflare-hub-patio-furniture-5bbd6a05ad) | 1,750 | 2,404,430 |
| [Christmas Decorations](https://mallflare.com/mallflare-hub-christmas-decorations-5c6252cdcf) | 1,549 | 1,492,270 |
| [Women's Clothing](https://mallflare.com/mallflare-hub-womens-clothing-af5579b60b) | 1,442 | 1,200,420 |
| [Suspension, Steering & Brake Parts](https://mallflare.com/mallflare-hub-car-suspension-steering-brakes-b0558b9022) | 1,273 | 1,151,240 |
| [Engine, Exhaust & Fuel System Parts](https://mallflare.com/mallflare-hub-car-engine-exhaust-parts-a971b73e78) | 1,185 | 1,916,930 |
| [Household Cleaning & Paper Supplies](https://mallflare.com/mallflare-hub-paper-laundry-cleaning-831a009e53) | 1,163 | 1,307,950 |
| [Ride-On Toys](https://mallflare.com/mallflare-hub-ride-on-toys-5f19b041b1) | 1,082 | 846,000 |
| [Home Storage & Organization](https://mallflare.com/mallflare-hub-home-storage-organization-bfb09ae4d8) | 1,077 | 576,420 |
| [Desks, Office Chairs & Filing Furniture](https://mallflare.com/mallflare-hub-desks-office-chairs-filing-furniture-a0587927f6) | 986 | 1,193,010 |
| [Coffee, Side & Living Room Tables](https://mallflare.com/mallflare-hub-coffee-side-living-room-tables-81afe8a390) | 923 | 787,250 |
| [Outdoor Structures, Shade & Awnings](https://mallflare.com/mallflare-hub-outdoor-structures-shade-awnings-adbbac1ca8) | 896 | 1,187,960 |
| [Raised Garden Beds & Planters](https://mallflare.com/mallflare-hub-raised-garden-beds-planters-17d6041d29) | 823 | 593,480 |
| [Cabinets, Sideboards & TV Stands](https://mallflare.com/mallflare-hub-cabinets-sideboards-tv-stands-b165bb0551) | 812 | 1,402,320 |
| [Outdoor Lighting & Decor](https://mallflare.com/mallflare-hub-outdoor-lighting-decor-3bbebf1fa5) | 712 | 693,390 |

---

## License

- Code (`python/`, `js/`): **MIT License**
- Catalog summary data (`data/mallflare_catalog_summary.json`): **CC-BY-4.0** — attribution: [Mallflare](https://mallflare.com/)
