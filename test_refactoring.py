"""Baseline and regression unit tests for Task 8 Safe Code Refactoring.

Before refactoring, this suite verifies the baseline behaviour of `original_code.py`.
Once refactoring starts, these tests run against `original_code.py` (unchanged
reference) and `refactored_code.py` at every single step.
"""

import copy
import io
import unittest
from contextlib import redirect_stdout

import original_code
import refactored_code


def make_sample_inventory():
    """Return a fresh sample inventory dictionary for each test."""
    return {
        "KB1": {"name": "Keyboard", "price": 450.0, "qty": 10},
        "MS2": {"name": "Mouse", "price": 250.0, "qty": 4},
        "HD3": {"name": "HDMI Cable", "price": 150.0, "qty": 12},
    }


class BaselineBehaviorTests(unittest.TestCase):
    """Baseline tests covering original_code.py behaviour."""

    target_module = original_code

    def test_vip_order_discount_free_shipping_and_points(self):
        inv = make_sample_inventory()
        order = {
            "id": 101,
            "customer": "Asha",
            "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}],
        }
        result = self.target_module.proc_ord(order, inv, ct="VIP")
        self.assertTrue(result["ok"])
        self.assertEqual(result["id"], 101)
        self.assertEqual(result["cust"], "Asha")
        self.assertEqual(result["tier"], "VIP")
        self.assertEqual(result["sub"], 1150.0)
        self.assertEqual(result["disc"], 172.5)
        self.assertEqual(result["ship"], 0.0)
        self.assertEqual(result["tax"], 175.95)
        self.assertEqual(result["tot"], 1153.45)
        self.assertEqual(result["pts"], 345)
        self.assertEqual(result["lines"], ["Keyboard x2 = 900.00", "Mouse x1 = 250.00"])
        # Verify stock was deducted
        self.assertEqual(inv["KB1"]["qty"], 8)
        self.assertEqual(inv["MS2"]["qty"], 3)

    def test_gold_order_discount_free_shipping_and_points(self):
        inv = make_sample_inventory()
        order = {"id": 201, "customer": "Ravi", "items": [{"sku": "MS2", "qty": 2}]}
        result = self.target_module.proc_ord(order, inv, ct="GOLD")
        self.assertTrue(result["ok"])
        self.assertEqual(result["sub"], 500.0)
        self.assertEqual(result["disc"], 50.0)
        self.assertEqual(result["ship"], 0.0)
        self.assertEqual(result["tax"], 81.0)
        self.assertEqual(result["tot"], 531.0)
        self.assertEqual(result["pts"], 106)

    def test_regular_order_below_500_gets_no_discount_and_pays_shipping(self):
        inv = make_sample_inventory()
        order = {"id": 102, "customer": "Vikram", "items": [{"sku": "HD3", "qty": 2}]}
        result = self.target_module.proc_ord(order, inv, ct="REGULAR")
        self.assertTrue(result["ok"])
        self.assertEqual(result["sub"], 300.0)
        self.assertEqual(result["disc"], 0.0)
        self.assertEqual(result["ship"], 50.0)
        self.assertEqual(result["tax"], 54.0)
        self.assertEqual(result["tot"], 404.0)
        self.assertEqual(result["pts"], 40)

    def test_regular_order_above_500_and_below_1000_gets_5_percent_discount_and_shipping(self):
        inv = make_sample_inventory()
        order = {"id": 202, "items": [{"sku": "KB1", "qty": 2}]}  # Default customer Guest
        result = self.target_module.proc_ord(order, inv, ct="REGULAR")
        self.assertTrue(result["ok"])
        self.assertEqual(result["cust"], "Guest")
        self.assertEqual(result["sub"], 900.0)
        self.assertEqual(result["disc"], 45.0)
        self.assertEqual(result["ship"], 50.0)
        self.assertEqual(result["tax"], 153.9)
        self.assertEqual(result["tot"], 1058.9)

    def test_regular_order_discounted_subtotal_1000_or_more_gets_free_shipping(self):
        inv = make_sample_inventory()
        order = {"id": 203, "customer": "Meera", "items": [{"sku": "KB1", "qty": 3}]}
        # Subtotal 1350, 5% disc = 67.5, discounted = 1282.5 >= 1000 -> ship 0.0
        result = self.target_module.proc_ord(order, inv, ct="REGULAR")
        self.assertTrue(result["ok"])
        self.assertEqual(result["ship"], 0.0)
        self.assertEqual(result["disc"], 67.5)

    def test_invalid_orders_do_not_deduct_stock(self):
        inv = make_sample_inventory()
        snapshot = copy.deepcopy(inv)

        self.assertEqual(self.target_module.proc_ord("not-a-dict", inv), {"ok": False, "err": "bad order"})
        self.assertEqual(self.target_module.proc_ord({"id": 1, "items": []}, inv), {"ok": False, "err": "empty items"})
        self.assertEqual(
            self.target_module.proc_ord({"id": 2, "items": [{"sku": "KB1", "qty": 0}]}, inv),
            {"ok": False, "err": "bad item"},
        )
        self.assertEqual(
            self.target_module.proc_ord({"id": 3, "items": [{"sku": "NOPE", "qty": 1}]}, inv),
            {"ok": False, "err": "missing sku: NOPE"},
        )
        # First item valid, second item out of stock -> must not deduct first item!
        self.assertEqual(
            self.target_module.proc_ord(
                {"id": 4, "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 99}]}, inv
            ),
            {"ok": False, "err": "no stock: MS2"},
        )
        self.assertEqual(inv, snapshot)

    def test_process_batch_summary_and_errors(self):
        inv = make_sample_inventory()
        orders = [
            {"id": 101, "customer": "Asha", "tier": "VIP", "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}]},
            {"id": 102, "customer": "Vikram", "tier": "REGULAR", "items": [{"sku": "HD3", "qty": 2}]},
            {"id": 103, "customer": "Neha", "tier": "GOLD", "items": [{"sku": "MS2", "qty": 10}]},
            {"customer": "MissingId", "items": [{"sku": "KB1", "qty": 1}]},
            {"id": 104, "customer": "Empty", "items": []},
        ]
        out = self.target_module.proc_batch(orders, inv, thr=5)
        self.assertEqual(len(out["processed"]), 2)
        self.assertEqual(len(out["errors"]), 3)
        self.assertEqual(out["errors"][0], {"id": 103, "err": "no stock: MS2"})
        self.assertEqual(out["errors"][1], {"id": None, "err": "bad order"})
        self.assertEqual(out["errors"][2], {"id": 104, "err": "empty items"})
        self.assertEqual(out["revenue"], 1557.45)
        self.assertEqual(out["discounts"], 172.5)
        self.assertEqual(out["tax"], 229.95)
        self.assertEqual(out["top_customer"], "Asha")
        self.assertEqual(out["low_stock"], ["MS2 (Mouse): 3 left"])
        self.assertIn("Processed: 2 | Failed: 3", out["report_text"])
        self.assertIn("Top Customer: Asha (1153.45)", out["report_text"])
        self.assertIn(" - MS2 (Mouse): 3 left", out["report_text"])

    def test_process_batch_preserves_existing_non_dict_attribute_error(self):
        # Existing baseline quirk documented in ORIGINAL_CODE_ANALYSIS.md
        inv = make_sample_inventory()
        with self.assertRaises(AttributeError):
            self.target_module.proc_batch(["invalid-order-entry"], inv)

    def test_check_stock_sorted_low_stock_items(self):
        inv = make_sample_inventory()
        self.assertEqual(self.target_module.chk_stk(inv, thr=5), ["MS2 (Mouse): 4 left"])
        self.assertEqual(
            self.target_module.chk_stk(inv, thr=10),
            ["KB1 (Keyboard): 10 left", "MS2 (Mouse): 4 left"],
        )

    def test_run_app_prints_expected_report(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.target_module.run_app()
        output = buf.getvalue()
        self.assertIn("=== STORE REPORT ===", output)
        self.assertIn("Processed: 2 | Failed: 1", output)
        self.assertIn("Revenue: 1557.45 | Discounts: 172.50 | Tax: 229.95", output)
        self.assertIn("Top Customer: Asha (1153.45)", output)
        self.assertIn(" - MS2 (Mouse): 3 left", output)


class RefactoredBehaviorTests(BaselineBehaviorTests):
    """Runs the exact baseline test suite against refactored_code.py."""

    target_module = refactored_code


class CleanRefactoredApiTests(unittest.TestCase):
    """Tests the clean named functions introduced in refactored_code.py."""

    def test_clean_pricing_helpers(self):
        self.assertEqual(refactored_code.calculate_discount(1000.0, "VIP"), 150.0)
        self.assertEqual(refactored_code.calculate_discount(500.0, "GOLD"), 50.0)
        self.assertEqual(refactored_code.calculate_discount(500.0, "REGULAR"), 25.0)
        self.assertEqual(refactored_code.calculate_discount(499.99, "REGULAR"), 0.0)

        self.assertEqual(refactored_code.calculate_shipping(200.0, "VIP"), 0.0)
        self.assertEqual(refactored_code.calculate_shipping(200.0, "GOLD"), 0.0)
        self.assertEqual(refactored_code.calculate_shipping(999.99, "REGULAR"), 50.0)
        self.assertEqual(refactored_code.calculate_shipping(1000.0, "REGULAR"), 0.0)

        self.assertEqual(refactored_code.calculate_tax(100.0), 18.0)
        self.assertEqual(refactored_code.calculate_loyalty_points(1153.45, "VIP"), 345)

    def test_clean_order_and_batch_names(self):
        inv = make_sample_inventory()
        order_result = refactored_code.process_order(
            {"id": 101, "customer": "Asha", "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}]},
            inv,
            customer_tier="VIP",
        )
        self.assertTrue(order_result["ok"])
        self.assertEqual(order_result["tot"], 1153.45)
        self.assertEqual(refactored_code.get_low_stock_alerts(inv, threshold=5), ["MS2 (Mouse): 3 left"])

    def test_unknown_tier_and_empty_batch_edge_cases(self):
        inv = make_sample_inventory()
        unknown_tier_result = refactored_code.process_order(
            {"id": 301, "customer": "Guest", "items": [{"sku": "KB1", "qty": 2}]},
            inv,
            customer_tier="SILVER",
        )
        self.assertEqual(unknown_tier_result["disc"], 0.0)
        self.assertEqual(unknown_tier_result["ship"], 50.0)
        self.assertEqual(unknown_tier_result["pts"], int(unknown_tier_result["tot"] // 10))

        empty_batch = refactored_code.process_order_batch([], make_sample_inventory())
        self.assertEqual(empty_batch["processed"], [])
        self.assertEqual(empty_batch["errors"], [])
        self.assertIsNone(empty_batch["top_customer"])
        self.assertEqual(empty_batch["revenue"], 0.0)

        # Verify identical output between original_code and refactored_code on full demo batch
        orig_inv = make_sample_inventory()
        ref_inv = make_sample_inventory()
        sample_orders = [
            {"id": 101, "customer": "Asha", "tier": "VIP", "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}]},
            {"id": 102, "customer": "Vikram", "tier": "REGULAR", "items": [{"sku": "HD3", "qty": 2}]},
            {"id": 103, "customer": "Neha", "tier": "GOLD", "items": [{"sku": "MS2", "qty": 10}]},
        ]
        self.assertEqual(
            original_code.proc_batch(sample_orders, orig_inv),
            refactored_code.process_order_batch(sample_orders, ref_inv),
        )
        self.assertEqual(orig_inv, ref_inv)


if __name__ == "__main__":
    unittest.main(verbosity=2)
