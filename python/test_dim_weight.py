import unittest
from dim_weight import calculate_parcel_billable_weight, parse_dimensions_cm


class DimWeightTests(unittest.TestCase):
    def test_light_flat_sign_under_usps_cubic_foot_threshold(self):
        l, w, h = parse_dimensions_cm("30x20x1")
        q = calculate_parcel_billable_weight(
            length_cm=l, width_cm=w, height_cm=h, actual_weight_kg=0.1, carrier_tier="usps"
        )
        self.assertEqual(q.dim_weight_lb, 0.0)
        self.assertEqual(q.billable_weight_lb, 1)
        self.assertEqual(q.surcharge_flags, ())

    def test_bulky_patio_box_triggers_dim_weight_and_additional_handling(self):
        # 130cm x 80cm x 40cm (~51.2in x 31.5in x 15.7in), 12kg (~26.5lb)
        q = calculate_parcel_billable_weight(
            length_cm=130, width_cm=80, height_cm=40, actual_weight_kg=12.0, carrier_tier="ups_retail"
        )
        self.assertGreater(q.dim_weight_lb, q.actual_weight_lb)
        self.assertIn("large_package_oversize_surcharge", q.surcharge_flags)

    def test_medium_furniture_additional_handling_flags(self):
        # 125cm x 45cm x 25cm (~49.2in x 17.7in x 9.8in), L+G = 104.3in -> length > 48in only
        q = calculate_parcel_billable_weight(
            length_cm=125, width_cm=45, height_cm=25, actual_weight_kg=8.0, carrier_tier="fedex_commercial"
        )
        self.assertIn("additional_handling_length_over_48in", q.surcharge_flags)
        self.assertNotIn("large_package_oversize_surcharge", q.surcharge_flags)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            calculate_parcel_billable_weight(
                length_cm=0, width_cm=10, height_cm=10, actual_weight_kg=1.0
            )


if __name__ == "__main__":
    unittest.main()
