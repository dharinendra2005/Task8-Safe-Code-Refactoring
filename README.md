# Task 8 – Refactor Safely (`Task8-Safe-Code-Refactoring`)

A beginner-friendly demonstration of **safe, step-by-step, AI-assisted code refactoring** in Python—transforming a messy 165-line script into clean, modular, well-documented functions while keeping every unit test passing at every step.

---

## Project Overview

In real software projects, rewriting messy code all at once is risky because small mistakes easily break existing behaviour. In this task, we start with a working but messy **Mini Store Order & Inventory System** ([`original_code.py`](./original_code.py)), lock down its behaviour with baseline unit tests ([`test_refactoring.py`](./test_refactoring.py)), and refactor it into [`refactored_code.py`](./refactored_code.py) across **6 small, test-verified commits**.

## Internship Task Objective

> "Use AI to refactor a messy 150-line file into clean functions. Keep tests passing at each step and commit in small steps with clear messages."

---

## Original Code Problems (`original_code.py`)

A full breakdown is in [`ORIGINAL_CODE_ANALYSIS.md`](./ORIGINAL_CODE_ANALYSIS.md). Key issues included:

1. **Duplicated Logic:** Order validation was copy-pasted inside both `proc_ord` and `proc_batch`, and low-stock alert formatting was duplicated in `proc_batch` and `chk_stk`.
2. **Long Functions:** `proc_ord` (59 lines) and `proc_batch` (66 lines) mixed validation, inventory mutation, pricing math, aggregation, and text formatting.
3. **Unclear Naming:** Cryptic names like `proc_ord`, `ct`, `s`, `d`, `sh`, `tx`, `tot`, `pts`, `thr`, `cn`, and `rpt`.
4. **Repeated Conditions & Magic Numbers:** `"VIP"` / `"GOLD"` / `"REGULAR"` checks appeared in three separate blocks, with hardcoded rates (`0.15`, `0.10`, `0.05`, `0.18`, `50.0`, `1000`, `500`).
5. **Baseline Bug Discovered:** `proc_batch` called `o.get("tier", "REGULAR")` before checking `isinstance(o, dict)`. We documented this quirk and kept a regression test so refactoring did not silently alter existing behaviour.

---

## Refactoring Approach (6 Controlled Steps)

Every step followed the same discipline: **1 change -> run all unit tests -> verify pass -> commit**. See [`REFACTORING_PROCESS.md`](./REFACTORING_PROCESS.md) for the exact AI prompts, reviews, and changes per step.

1. **Step 1:** Extract duplicated order validation (`validate_order`) and reuse low-stock alerts (`chk_stk`).
2. **Step 2:** Split large `proc_ord` and `proc_batch` functions into 7 focused helper functions.
3. **Step 3:** Rename cryptic functions and variables to clear English names (keeping thin compatibility aliases).
4. **Step 4:** Extract magic numbers into named constants and organize the module into 6 logical sections.
5. **Step 5:** Add Python type hints, docstrings, and concise "why" comments.
6. **Step 6:** Unify repeated tier `if/elif` chains into a single `TIER_RULES` lookup table.

---

## Clean Function Structure (`refactored_code.py`)

`refactored_code.py` is organized into six clean sections:

1. **Configuration Constants & Tier Rules:** `TAX_RATE`, `STANDARD_SHIPPING_FEE`, `FREE_SHIPPING_THRESHOLD`, `TIER_RULES`, `DEFAULT_TIER_RULE`
2. **Validation & Inventory Helpers:** `validate_order`, `deduct_and_bill_items`, `get_low_stock_alerts`
3. **Pricing & Loyalty Calculations:** `get_tier_rule`, `calculate_discount`, `calculate_shipping`, `calculate_tax`, `calculate_loyalty_points`
4. **Order & Batch Processing:** `process_order`, `process_order_batch`
5. **Reporting & Demo Runner:** `find_top_customer`, `format_store_report`, `run_store_demo`
6. **Backward-Compatible Aliases:** `proc_ord`, `proc_batch`, `chk_stk`, `run_app`

---

## Testing Strategy

Our test suite in [`test_refactoring.py`](./test_refactoring.py) runs **23 unit tests** covering:
- **`BaselineBehaviorTests` (10 tests):** Verifies `original_code.py` remains untouched and functional.
- **`RefactoredBehaviorTests` (10 tests):** Runs the exact same 10 baseline tests against `refactored_code.py`.
- **`CleanRefactoredApiTests` (3 tests):** Tests individual clean helpers (`calculate_discount`, `calculate_shipping`, `calculate_tax`, `calculate_loyalty_points`), edge cases (unknown tier, empty batch), and direct equivalence between `original_code.proc_batch` and `refactored_code.process_order_batch`.

Full step-by-step results are recorded in [`REFACTORING_TEST_REPORT.md`](./REFACTORING_TEST_REPORT.md).

---

## How to Run the Program & Tests

```bash
# 1. Clone the repository
git clone https://github.com/dharinendra2005/Task8-Safe-Code-Refactoring.git
cd Task8-Safe-Code-Refactoring

# 2. Run original and refactored demos (both print the identical report)
python original_code.py
python refactored_code.py

# 3. Run the complete unit test suite
python -m unittest -v test_refactoring.py
```

---

## Before and After Comparison (Real Project Snippets)

### BEFORE (`original_code.py` — repeated tier logic, magic numbers, cryptic names)
```python
    d = 0.0
    if ct == "VIP":
        d = round(s * 0.15, 2)
    elif ct == "GOLD":
        d = round(s * 0.10, 2)
    elif ct == "REGULAR":
        if s >= 500:
            d = round(s * 0.05, 2)
    sub_d = round(s - d, 2)
    sh = 0.0
    if ct == "VIP" or ct == "GOLD":
        sh = 0.0
    else:
        if sub_d < 1000:
            sh = 50.0
```

### AFTER (`refactored_code.py` — single `TIER_RULES` table + small clear functions)
```python
def calculate_discount(subtotal: float, customer_tier: str) -> float:
    """Compute the tier-based discount amount rounded to 2 decimal places."""
    rule = get_tier_rule(customer_tier)
    if subtotal >= rule["min_discount_subtotal"] and rule["discount_rate"] > 0:
        return round(subtotal * rule["discount_rate"], 2)
    return 0.0


def calculate_shipping(discounted_subtotal: float, customer_tier: str) -> float:
    """Compute shipping fee; qualifying tiers and subtotals ship free."""
    rule = get_tier_rule(customer_tier)
    if rule["free_shipping"] or discounted_subtotal >= FREE_SHIPPING_THRESHOLD:
        return 0.0
    return STANDARD_SHIPPING_FEE
```

| Dimension | BEFORE (`original_code.py`) | AFTER (`refactored_code.py`) |
| :--- | :--- | :--- |
| Function sizes | 2 huge functions (59 & 66 lines) | 12 small single-purpose functions |
| Duplicated logic | Validation & low-stock checks repeated | Zero duplicate validation or alert code |
| Tier rules | Repeated in 3 separate `if/elif` chains | Unified in one `TIER_RULES` dictionary |
| Naming & types | Cryptic (`ct`, `s`, `sh`, `tx`, `thr`) | Clear names + type hints + docstrings |

---

## What I Learned

1. **Tests come first:** Writing baseline tests before editing any line turns refactoring from guesswork into a safe, repeatable engineering process.
2. **Preserve quirks during refactoring:** When baseline tests exposed a pre-existing `AttributeError` quirk in `proc_batch`, documenting and preserving it kept refactoring strictly separated from bug-fixing.
3. **Small steps catch mistakes fast:** Making one focused change per Git commit meant any mistake would be trivial to spot or revert.
4. **Centralizing rules pays off:** Moving scattered tier `if/elif` branches into `TIER_RULES` made the pricing logic much easier to read and extend.
