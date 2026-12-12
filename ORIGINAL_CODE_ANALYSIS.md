# Original Code Analysis (`original_code.py`)

This document explains the structure and code-quality issues of the baseline **Mini Store Order & Inventory System** in [`original_code.py`](./original_code.py) (165 lines) before any refactoring begins.

---

## 1. What the Program Does

`original_code.py` simulates an in-memory store order and inventory processor with four functions:

1. `proc_ord(o, inv, ct="REGULAR")` — Validates a single order, checks and deducts item quantities from `inv`, computes subtotal, tier discount, shipping fee, 18% tax, final total, and loyalty points, and returns a result dictionary.
2. `proc_batch(ords, inv, thr=5)` — Processes a list of orders, tracks successful orders and error entries, totals revenue/discounts/tax, identifies the top customer, finds low-stock items, and formats a text report.
3. `chk_stk(inv, thr=5)` — Returns a sorted list of low-stock alert strings for items with `qty <= thr`.
4. `run_app()` — Runs a sample 3-order demonstration and prints the report.

---

## 2. Identified Code Problems (In Simple English)

### A. Duplicated Code
1. **Order validation is written twice:**
   - Inside `proc_ord` (lines 4–15), the code checks whether `o` is a dict with `"items"` and `"id"`, whether `"items"` is non-empty, and whether each item has valid `"sku"`, `"qty"`, and enough stock.
   - Inside `proc_batch` (lines 71–90), the exact same validation loop is copy-pasted again before calling `proc_ord(o, inv, ct)`.
2. **Low-stock checking is written twice:**
   - `proc_batch` (lines 106–109) loops over `sorted(inv.keys())` and formats `"SKU (Name): qty left"`.
   - `chk_stk` (lines 136–141) contains the exact same loop and string formatting.

### B. Long, Overloaded Functions
- `proc_ord` is **59 lines** and mixes 6 separate jobs: input validation, stock deduction, discount rules, shipping rules, tax/points math, and output formatting.
- `proc_batch` is **66 lines** and mixes 5 separate jobs: duplicate validation, calling `proc_ord`, revenue/customer aggregation, low-stock scanning, and multi-line report formatting.

### C. Unclear Variable and Function Names
- Function names like `proc_ord`, `proc_batch`, and `chk_stk` are hard to guess at a glance.
- Short/cryptic variables (`o`, `inv`, `ct`, `s`, `d`, `sub_d`, `sh`, `tx`, `tot`, `pts`, `itm`, `lt`, `f`, `thr`, `k`, `cn`, `val`, `top_c`, `top_v`, `rpt`, `x`) force beginners to trace every line just to know what a variable holds.

### D. Repeated Tier Conditions
Inside `proc_ord`, customer tier (`"VIP"`, `"GOLD"`, `"REGULAR"`) is checked in **three separate `if/elif/else` blocks**:
1. Calculating the discount (`0.15`, `0.10`, `0.05` when `>= 500`).
2. Deciding free shipping (`VIP` and `GOLD` get free shipping; others pay `50.0` if discounted subtotal `< 1000`).
3. Calculating loyalty points (`* 3`, `* 2`, `* 1`).

### E. Magic Numbers & Missing Docstrings
- Important business rules (`0.15`, `0.10`, `0.05`, `500`, `1000`, `50.0`, `0.18`, `10`, `5`) are hardcoded directly inside calculations with no named constants or explanatory comments/docstrings.

---

## 3. Existing Quirks & Baseline Bug (Do Not Silently Change)

During baseline testing, we observed the exact behaviour of `original_code.py` (including one existing bug):

1. **Existing Bug in `proc_batch` (Line 71 vs Line 72):**
   - `proc_batch` calls `ct = o.get("tier", "REGULAR")` **before** checking `if not isinstance(o, dict) or "items" not in o or "id" not in o:`.
   - As a result, passing a non-dict entry (e.g., `"invalid-order-entry"`) raises `AttributeError`, whereas passing a dict missing `"id"` or `"items"` records `{"id": None, "err": "bad order"}`.
   - Per safe-refactoring rules, this existing behaviour is documented here and **preserved during refactoring** rather than silently altered.
2. **Pre-deduction validation:** `proc_ord` validates every item first before deducting inventory (so an order with 1 valid item and 1 out-of-stock item fails cleanly without partially deducting stock).
3. **Batch error record format:** `proc_batch` records `{"id": None, "err": "bad order"}` when a dict order is missing `"id"` or `"items"`.
4. **Rounding & Tax:** Currency values are rounded to 2 decimal places (`round(..., 2)`), and tax is calculated as `round(discounted_subtotal * 0.18, 2)`.
5. **Loyalty Points:** Calculated as `int(total // 10) * multiplier` (`3` for VIP, `2` for GOLD, `1` for others).

---

## 4. Refactoring Plan (6 Safe Steps)

1. **Step 1:** Extract repeated validation and low-stock alert logic into reusable functions.
2. **Step 2:** Break the large `proc_ord` and `proc_batch` functions into smaller single-purpose functions (discount, shipping, tax/points, customer stats, report formatting).
3. **Step 3:** Improve variable and function names (while keeping backward-compatible aliases for original callers).
4. **Step 4:** Organize related constants and functions logically into clear sections (configuration, validation, pricing, processing, reporting).
5. **Step 5:** Improve readability and add clear docstrings, type hints, and concise comments.
6. **Step 6:** Remove remaining unnecessary duplication (such as repeated tier configuration lookups) without changing any output.
