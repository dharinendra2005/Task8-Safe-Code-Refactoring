# Refactoring Test Report

All test results below were observed directly by running `python -m unittest -v test_refactoring.py` after each step.

---

## Step-by-Step Test Execution Summary

| Step | Refactoring Change | Tests Executed | Result |
| :--- | :--- | :--- | :--- |
| Baseline (`b675c2b`) | Original messy `original_code.py` + baseline test suite | 10 baseline tests (`BaselineBehaviorTests`) | `Ran 10 tests in 0.006s` — **OK** |
| Step 1 (`b86a0a8`) | Extract repeated `validate_order` and reuse `chk_stk` | 10 baseline + 10 refactored tests (`20` total) | `Ran 20 tests in 0.003s` — **OK** |
| Step 2 (`631c1db`) | Split `proc_ord` and `proc_batch` into 7 small helpers | 10 baseline + 10 refactored tests (`20` total) | `Ran 20 tests in 0.003s` — **OK** |
| Step 3 (`fd99ba2`) | Improve variable & function names + add clean API tests | 10 baseline + 10 refactored + 2 clean API tests (`22` total) | `Ran 22 tests in 0.003s` — **OK** |
| Step 4 (`0fb8260`) | Extract named constants & organize into 6 logical sections | 10 baseline + 10 refactored + 2 clean API tests (`22` total) | `Ran 22 tests in 0.003s` — **OK** |
| Step 5 (`3b98b88`) | Add docstrings, type hints, and targeted comments | 10 baseline + 10 refactored + 2 clean API tests (`22` total) | `Ran 22 tests in 0.003s` — **OK** |
| Step 6 (`b41e977`) | Unify `TIER_RULES` table, simplify helpers & add edge/equivalence tests | 10 baseline + 10 refactored + 3 clean API/edge tests (`23` total) | `Ran 23 tests in 0.004s` — **OK** |

---

## What Was Tested

1. **Normal Inputs:**
   - VIP order (`15%` discount, free shipping, `3x` loyalty points, inventory deduction).
   - GOLD order (`10%` discount, free shipping, `2x` loyalty points).
   - REGULAR order below `500` (`0%` discount, `50.0` shipping fee, `1x` points).
   - REGULAR order `>= 500` and discounted subtotal `< 1000` (`5%` discount, `50.0` shipping fee).
   - Batch processing with mixed valid and invalid orders, revenue/discount/tax totals, top customer, and low-stock alerts.
2. **Edge Cases:**
   - REGULAR order with discounted subtotal `>= 1000` (qualifies for free shipping).
   - Unknown tier fallback (`"SILVER"` falls back to `DEFAULT_TIER_RULE`).
   - Empty order batch (`[]` returns zero revenue and `top_customer: None`).
   - Sorted low-stock reporting across multiple threshold values.
3. **Invalid Inputs & Existing Quirks:**
   - Non-dict order, empty items list, zero/negative item quantity, missing SKU, and out-of-stock second item (verifies inventory is not partially deducted).
   - Preserved baseline `AttributeError` when a non-dict item is passed into `proc_batch`.
4. **Direct Equivalence Check:**
   - `original_code.proc_batch(sample_orders, orig_inv)` produces the exact same dictionary and final inventory state as `refactored_code.process_order_batch(sample_orders, ref_inv)`.

---

## Demo Output Verification (`original_code.py` vs `refactored_code.py`)

Both scripts produce identical console output:

```text
=== STORE REPORT ===
Processed: 2 | Failed: 1
Revenue: 1557.45 | Discounts: 172.50 | Tax: 229.95
Top Customer: Asha (1153.45)
Low Stock Alerts:
 - MS2 (Mouse): 3 left
```
