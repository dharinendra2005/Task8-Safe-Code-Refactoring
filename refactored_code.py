"""Mini Store Order & Inventory System (Refactored).

Safely refactored from `original_code.py` in controlled, test-verified steps
to improve modularity, naming, readability, and maintainability while
preserving the exact original business behaviour.
"""

from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 1. Configuration Constants & Tier Rules
# ---------------------------------------------------------------------------
TAX_RATE = 0.18
STANDARD_SHIPPING_FEE = 50.0
FREE_SHIPPING_THRESHOLD = 1000.0
POINTS_CURRENCY_STEP = 10
DEFAULT_LOW_STOCK_THRESHOLD = 5

# Single source of truth for customer tier benefits (preserves original rules).
TIER_RULES: Dict[str, Dict[str, Any]] = {
    "VIP": {
        "discount_rate": 0.15,
        "min_discount_subtotal": 0.0,
        "free_shipping": True,
        "points_multiplier": 3,
    },
    "GOLD": {
        "discount_rate": 0.10,
        "min_discount_subtotal": 0.0,
        "free_shipping": True,
        "points_multiplier": 2,
    },
    "REGULAR": {
        "discount_rate": 0.05,
        "min_discount_subtotal": 500.0,
        "free_shipping": False,
        "points_multiplier": 1,
    },
}

DEFAULT_TIER_RULE: Dict[str, Any] = {
    "discount_rate": 0.0,
    "min_discount_subtotal": 0.0,
    "free_shipping": False,
    "points_multiplier": 1,
}


# ---------------------------------------------------------------------------
# 2. Validation & Inventory Helpers
# ---------------------------------------------------------------------------
def validate_order(order: Any, inventory: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """Validate order structure and inventory availability without mutating stock.

    Returns an error string if invalid, or None if the order is valid.
    """
    if not isinstance(order, dict) or "items" not in order or "id" not in order:
        return "bad order"
    if len(order["items"]) == 0:
        return "empty items"

    for item in order["items"]:
        if "sku" not in item or "qty" not in item or item["qty"] <= 0:
            return "bad item"
        sku = item["sku"]
        if sku not in inventory:
            return f"missing sku: {sku}"
        if inventory[sku]["qty"] < item["qty"]:
            return f"no stock: {sku}"
    return None


def deduct_and_bill_items(
    items: List[Dict[str, Any]],
    inventory: Dict[str, Dict[str, Any]],
) -> Tuple[float, List[str]]:
    """Deduct validated quantities from inventory and build formatted line items."""
    subtotal = 0.0
    line_items: List[str] = []

    for item in items:
        product = inventory[item["sku"]]
        quantity = item["qty"]
        line_total = round(product["price"] * quantity, 2)
        subtotal = round(subtotal + line_total, 2)
        product["qty"] -= quantity
        line_items.append(f"{product['name']} x{quantity} = {line_total:.2f}")

    return subtotal, line_items


def get_low_stock_alerts(
    inventory: Dict[str, Dict[str, Any]],
    threshold: int = DEFAULT_LOW_STOCK_THRESHOLD,
) -> List[str]:
    """Return sorted alert strings for SKUs whose stock is at or below threshold."""
    return [
        f"{sku} ({inventory[sku]['name']}): {inventory[sku]['qty']} left"
        for sku in sorted(inventory.keys())
        if inventory[sku]["qty"] <= threshold
    ]


# ---------------------------------------------------------------------------
# 3. Pricing & Loyalty Calculations
# ---------------------------------------------------------------------------
def get_tier_rule(customer_tier: str) -> Dict[str, Any]:
    """Return pricing and loyalty rules for a customer tier."""
    return TIER_RULES.get(customer_tier, DEFAULT_TIER_RULE)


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


def calculate_tax(discounted_subtotal: float) -> float:
    """Compute GST tax on the discounted subtotal."""
    return round(discounted_subtotal * TAX_RATE, 2)


def calculate_loyalty_points(total: float, customer_tier: str) -> int:
    """Compute loyalty points earned based on final order total and tier."""
    rule = get_tier_rule(customer_tier)
    base_points = int(total // POINTS_CURRENCY_STEP)
    return base_points * rule["points_multiplier"]


# ---------------------------------------------------------------------------
# 4. Order & Batch Processing
# ---------------------------------------------------------------------------
def process_order(
    order: Any,
    inventory: Dict[str, Dict[str, Any]],
    customer_tier: str = "REGULAR",
) -> Dict[str, Any]:
    """Validate, deduct stock, and price a single customer order."""
    # Validate all items up front so failed orders never partially deduct inventory.
    validation_error = validate_order(order, inventory)
    if validation_error is not None:
        return {"ok": False, "err": validation_error}

    subtotal, line_items = deduct_and_bill_items(order["items"], inventory)
    discount = calculate_discount(subtotal, customer_tier)
    discounted_subtotal = round(subtotal - discount, 2)
    shipping_fee = calculate_shipping(discounted_subtotal, customer_tier)
    tax = calculate_tax(discounted_subtotal)
    total = round(discounted_subtotal + tax + shipping_fee, 2)
    loyalty_points = calculate_loyalty_points(total, customer_tier)

    return {
        "ok": True,
        "id": order["id"],
        "cust": order.get("customer", "Guest"),
        "tier": customer_tier,
        "lines": line_items,
        "sub": subtotal,
        "disc": discount,
        "ship": shipping_fee,
        "tax": tax,
        "tot": total,
        "pts": loyalty_points,
    }


def process_order_batch(
    orders: List[Any],
    inventory: Dict[str, Dict[str, Any]],
    low_stock_threshold: int = DEFAULT_LOW_STOCK_THRESHOLD,
) -> Dict[str, Any]:
    """Process a batch of orders and return totals, errors, and formatted report."""
    processed_orders: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []
    total_revenue = 0.0
    total_discounts = 0.0
    total_tax = 0.0
    customer_totals: Dict[str, float] = {}

    for order in orders:
        # Read tier before delegating to preserve exact baseline AttributeError on non-dicts.
        customer_tier = order.get("tier", "REGULAR")
        order_result = process_order(order, inventory, customer_tier=customer_tier)
        if not order_result["ok"]:
            order_id = order["id"] if isinstance(order, dict) and "id" in order and "items" in order else None
            errors.append({"id": order_id, "err": order_result["err"]})
            continue

        processed_orders.append(order_result)
        total_revenue = round(total_revenue + order_result["tot"], 2)
        total_discounts = round(total_discounts + order_result["disc"], 2)
        total_tax = round(total_tax + order_result["tax"], 2)

        customer_name = order_result["cust"]
        customer_totals[customer_name] = round(
            customer_totals.get(customer_name, 0.0) + order_result["tot"], 2
        )

    low_stock_alerts = get_low_stock_alerts(inventory, threshold=low_stock_threshold)
    top_customer, highest_total = find_top_customer(customer_totals)
    report_text = format_store_report(
        processed_orders,
        errors,
        total_revenue,
        total_discounts,
        total_tax,
        top_customer,
        highest_total,
        low_stock_alerts,
    )

    return {
        "processed": processed_orders,
        "errors": errors,
        "revenue": total_revenue,
        "discounts": total_discounts,
        "tax": total_tax,
        "top_customer": top_customer,
        "low_stock": low_stock_alerts,
        "report_text": report_text,
    }


# ---------------------------------------------------------------------------
# 5. Reporting & Demo Runner
# ---------------------------------------------------------------------------
def find_top_customer(customer_totals: Dict[str, float]) -> Tuple[Optional[str], float]:
    """Identify the highest-spending customer and their total spend."""
    if not customer_totals:
        return None, -1.0
    top_customer = max(customer_totals, key=lambda name: customer_totals[name])
    return top_customer, customer_totals[top_customer]


def format_store_report(
    processed_orders: List[Dict[str, Any]],
    errors: List[Dict[str, Any]],
    total_revenue: float,
    total_discounts: float,
    total_tax: float,
    top_customer: Optional[str],
    highest_total: float,
    low_stock_alerts: List[str],
) -> str:
    """Build a human-readable summary report for a processed batch."""
    report_lines = [
        "=== STORE REPORT ===",
        f"Processed: {len(processed_orders)} | Failed: {len(errors)}",
        f"Revenue: {total_revenue:.2f} | Discounts: {total_discounts:.2f} | Tax: {total_tax:.2f}",
    ]
    if top_customer is not None:
        report_lines.append(f"Top Customer: {top_customer} ({highest_total:.2f})")
    if low_stock_alerts:
        report_lines.append("Low Stock Alerts:")
        report_lines.extend(f" - {alert}" for alert in low_stock_alerts)
    return "\n".join(report_lines)


def run_store_demo() -> None:
    """Execute a sample 3-order store run and print the summary report."""
    inventory = {
        "KB1": {"name": "Keyboard", "price": 450.0, "qty": 10},
        "MS2": {"name": "Mouse", "price": 250.0, "qty": 4},
        "HD3": {"name": "HDMI Cable", "price": 150.0, "qty": 12},
    }
    sample_orders = [
        {"id": 101, "customer": "Asha", "tier": "VIP", "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}]},
        {"id": 102, "customer": "Vikram", "tier": "REGULAR", "items": [{"sku": "HD3", "qty": 2}]},
        {"id": 103, "customer": "Neha", "tier": "GOLD", "items": [{"sku": "MS2", "qty": 10}]},
    ]
    summary = process_order_batch(sample_orders, inventory)
    print(summary["report_text"])


# ---------------------------------------------------------------------------
# 6. Backward-Compatible Aliases
# ---------------------------------------------------------------------------
def proc_ord(o: Any, inv: Dict[str, Dict[str, Any]], ct: str = "REGULAR") -> Dict[str, Any]:
    """Backward-compatible wrapper for `process_order`."""
    return process_order(o, inv, customer_tier=ct)


def proc_batch(
    ords: List[Any],
    inv: Dict[str, Dict[str, Any]],
    thr: int = DEFAULT_LOW_STOCK_THRESHOLD,
) -> Dict[str, Any]:
    """Backward-compatible wrapper for `process_order_batch`."""
    return process_order_batch(ords, inv, low_stock_threshold=thr)


def chk_stk(inv: Dict[str, Dict[str, Any]], thr: int = DEFAULT_LOW_STOCK_THRESHOLD) -> List[str]:
    """Backward-compatible wrapper for `get_low_stock_alerts`."""
    return get_low_stock_alerts(inv, threshold=thr)


def run_app() -> None:
    """Backward-compatible wrapper for `run_store_demo`."""
    run_store_demo()


if __name__ == "__main__":
    run_store_demo()
