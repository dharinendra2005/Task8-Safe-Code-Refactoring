# Step-by-Step AI-Assisted Refactoring Process

This document records every small, controlled refactoring step used to transform [`original_code.py`](./original_code.py) into [`refactored_code.py`](./refactored_code.py). At every step, unit tests in [`test_refactoring.py`](./test_refactoring.py) were executed and verified before committing.

---

## Baseline Step (`b675c2b`)

- **Goal:** Establish a safety net before modifying any code.
- **Actions:** Created [`original_code.py`](./original_code.py) (165 lines), analyzed code smells in [`ORIGINAL_CODE_ANALYSIS.md`](./ORIGINAL_CODE_ANALYSIS.md), and wrote 10 baseline tests in [`test_refactoring.py`](./test_refactoring.py).
- **Discovery:** Baseline testing caught an existing bug where `proc_batch` calls `o.get("tier", "REGULAR")` before checking `isinstance(o, dict)`. We documented this quirk and added a regression test so refactoring would not silently alter original behaviour.
- **Test Result:** `Ran 10 tests in 0.006s` — `OK`.

---

## Step 1: Extract Repeated Code into Reusable Functions (`b86a0a8`)

1. **What Needed Improvement:**
   - Order validation (`isinstance(o, dict)`, empty items, `sku`/`qty` checks, stock check) was duplicated inside both `proc_ord` and `proc_batch`.
   - Low-stock scanning (`sorted(inv.keys())` loop) was duplicated inside both `proc_batch` and `chk_stk`.
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Extract only the duplicated order validation and low-stock check in `refactored_code.py` into reusable helpers (`validate_order` and `chk_stk`) without changing outputs or exception behaviour."
   - *Suggestion:* Create `validate_order(o, inv)` returning `None` or the exact error string, and call `chk_stk(inv, thr)` inside `proc_batch`.
3. **Review of Suggestion:**
   - Safe and minimal. Keeps `o.get("tier", "REGULAR")` at the start of `proc_batch` so non-dict behaviour matches baseline.
4. **Changes Applied:** Added `validate_order(o, inv)`, reused it in `proc_ord` and `proc_batch`, and replaced the duplicate loop in `proc_batch` with `chk_stk(inv, thr)`. Added `RefactoredBehaviorTests` in `test_refactoring.py`.
5. **Test Result:** `Ran 20 tests in 0.003s` — `OK`.

---

## Step 2: Break Large Functions into Smaller Functions (`631c1db`)

1. **What Needed Improvement:**
   - `proc_ord` (59 lines) mixed stock deduction, discount, shipping, tax, and loyalty points.
   - `proc_batch` (66 lines) mixed batch iteration, top-customer lookup, and report string formatting.
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Split `proc_ord` and `proc_batch` in `refactored_code.py` into small single-purpose helper functions while keeping all outputs identical."
   - *Suggestion:* Extract `deduct_and_bill_items`, `calc_disc`, `calc_ship`, `calc_tax`, `calc_pts`, `find_top_cust`, and `build_rpt_text`.
3. **Review of Suggestion:**
   - Also removes the redundant validation pass in `proc_batch` because `proc_ord` already invokes `validate_order` and returns `{"ok": False, "err": ...}` without deducting stock.
4. **Changes Applied:** Split both monolithic functions into 7 focused helpers.
5. **Test Result:** `Ran 20 tests in 0.003s` — `OK`.

---

## Step 3: Improve Variable and Function Names (`fd99ba2`)

1. **What Needed Improvement:**
   - Cryptic identifiers (`proc_ord`, `proc_batch`, `chk_stk`, `o`, `inv`, `ct`, `s`, `d`, `sh`, `tx`, `tot`, `pts`, `itm`, `lt`, `thr`, `cn`, `val`, `rpt`).
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Rename all cryptic functions and variables in `refactored_code.py` to descriptive English names, and keep thin backward-compatible wrapper aliases (`proc_ord`, `proc_batch`, `chk_stk`, `run_app`) so existing callers and baseline tests do not break."
   - *Suggestion:* Rename to `process_order`, `process_order_batch`, `get_low_stock_alerts`, `run_store_demo`, `calculate_discount`, `calculate_shipping`, `calculate_tax`, `calculate_loyalty_points`, `find_top_customer`, and `format_store_report`.
3. **Review of Suggestion:**
   - Verified keyword-argument compatibility (`ct=` and `thr=`) via thin wrapper functions at the bottom of `refactored_code.py`.
4. **Changes Applied:** Renamed functions and local variables across `refactored_code.py` and added `CleanRefactoredApiTests` in `test_refactoring.py`.
5. **Test Result:** `Ran 22 tests in 0.003s` — `OK`.

---

## Step 4: Organize Related Operations Logically (`0fb8260`)

1. **What Needed Improvement:**
   - Magic numbers (`0.18`, `50.0`, `1000.0`, `500.0`, `10`, `5`, `0.15`, `0.10`, `0.05`) were scattered throughout functions, and related functions were not grouped by responsibility.
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Replace magic numbers in `refactored_code.py` with named module constants and organize functions into numbered sections by responsibility."
   - *Suggestion:* Group the file into 6 clear sections: (1) Configuration Constants, (2) Validation & Inventory Helpers, (3) Pricing & Loyalty Calculations, (4) Order & Batch Processing, (5) Reporting & Demo Runner, (6) Backward-Compatible Aliases.
3. **Review of Suggestion:**
   - Clean layout that makes it immediately clear to any beginner where to look for rules, validation, pricing, or reporting.
4. **Changes Applied:** Extracted constants and organized functions into the 6 sections.
5. **Test Result:** `Ran 22 tests in 0.003s` — `OK`.

---

## Step 5: Improve Readability and Add Useful Comments (`3b98b88`)

1. **What Needed Improvement:**
   - Functions lacked type hints, docstrings, and comments explaining non-obvious design constraints (such as why validation runs before stock deduction and why `order.get("tier", "REGULAR")` runs before type validation in `process_order_batch`).
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Add Python type hints, concise docstrings, and short 'why' comments to `refactored_code.py` without changing any runtime logic."
   - *Suggestion:* Add `typing` annotations (`Any`, `Dict`, `List`, `Optional`, `Tuple`), single-sentence docstrings, and two targeted inline comments.
3. **Review of Suggestion:**
   - Easy for beginners to read without noisy comments on obvious lines.
4. **Changes Applied:** Added module docstring, function docstrings, type annotations, and inline comments.
5. **Test Result:** `Ran 22 tests in 0.003s` — `OK`.

---

## Step 6: Remove Unnecessary Duplication Without Changing Functionality (`b41e977`)

1. **What Needed Improvement:**
   - Customer tier checks (`"VIP"`, `"GOLD"`, `"REGULAR"`) were still repeated across three separate functions (`calculate_discount`, `calculate_shipping`, `calculate_loyalty_points`).
2. **AI Prompt & Suggestion Used:**
   - *Prompt:* "Unify the repeated `"VIP"` / `"GOLD"` / `"REGULAR"` conditionals in `refactored_code.py` into a single `TIER_RULES` lookup table without changing any calculation output."
   - *Suggestion:* Define `TIER_RULES` + `DEFAULT_TIER_RULE` and a `get_tier_rule(customer_tier)` helper, then simplify `calculate_discount`, `calculate_shipping`, and `calculate_loyalty_points` to read from it. Also simplify `get_low_stock_alerts` and `find_top_customer`.
3. **Review of Suggestion:**
   - Adding a new tier (e.g., `"PLATINUM"`) now requires editing only `TIER_RULES` instead of hunting across three functions. Checked tie-breaking behaviour in `find_top_customer` (`max` preserves first-seen key on ties, matching the original `>` comparison).
4. **Changes Applied:** Replaced repeated tier `if/elif` chains with `TIER_RULES` + `get_tier_rule`, and added unknown-tier, empty-batch, and full `original_code` vs `refactored_code` equivalence tests in `test_refactoring.py`.
5. **Test Result:** `Ran 23 tests in 0.004s` — `OK`.
