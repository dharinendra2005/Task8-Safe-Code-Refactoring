# Mini Store Order & Inventory System (Refactored Step 2: Split large functions)


def validate_order(o, inv):
    if not isinstance(o, dict) or "items" not in o or "id" not in o:
        return "bad order"
    if len(o["items"]) == 0:
        return "empty items"
    for itm in o["items"]:
        if "sku" not in itm or "qty" not in itm or itm["qty"] <= 0:
            return "bad item"
        if itm["sku"] not in inv:
            return "missing sku: " + str(itm["sku"])
        if inv[itm["sku"]]["qty"] < itm["qty"]:
            return "no stock: " + str(itm["sku"])
    return None


def deduct_and_bill_items(items, inv):
    s = 0.0
    lines = []
    for itm in items:
        p = inv[itm["sku"]]["price"]
        q = itm["qty"]
        lt = round(p * q, 2)
        s = round(s + lt, 2)
        inv[itm["sku"]]["qty"] = inv[itm["sku"]]["qty"] - q
        lines.append(inv[itm["sku"]]["name"] + " x" + str(q) + " = " + f"{lt:.2f}")
    return s, lines


def calc_disc(s, ct):
    if ct == "VIP":
        return round(s * 0.15, 2)
    if ct == "GOLD":
        return round(s * 0.10, 2)
    if ct == "REGULAR" and s >= 500:
        return round(s * 0.05, 2)
    return 0.0


def calc_ship(sub_d, ct):
    if ct == "VIP" or ct == "GOLD":
        return 0.0
    if sub_d < 1000:
        return 50.0
    return 0.0


def calc_tax(sub_d):
    return round(sub_d * 0.18, 2)


def calc_pts(tot, ct):
    if ct == "VIP":
        return int(tot // 10) * 3
    if ct == "GOLD":
        return int(tot // 10) * 2
    return int(tot // 10)


def proc_ord(o, inv, ct="REGULAR"):
    err = validate_order(o, inv)
    if err is not None:
        return {"ok": False, "err": err}
    s, lines = deduct_and_bill_items(o["items"], inv)
    d = calc_disc(s, ct)
    sub_d = round(s - d, 2)
    sh = calc_ship(sub_d, ct)
    tx = calc_tax(sub_d)
    tot = round(sub_d + tx + sh, 2)
    pts = calc_pts(tot, ct)
    return {
        "ok": True,
        "id": o["id"],
        "cust": o.get("customer", "Guest"),
        "tier": ct,
        "lines": lines,
        "sub": s,
        "disc": d,
        "ship": sh,
        "tax": tx,
        "tot": tot,
        "pts": pts,
    }


def chk_stk(inv, thr=5):
    low = []
    for k in sorted(inv.keys()):
        if inv[k]["qty"] <= thr:
            low.append(k + " (" + inv[k]["name"] + "): " + str(inv[k]["qty"]) + " left")
    return low


def find_top_cust(cust_tot):
    top_c = None
    top_v = -1.0
    for cn, val in cust_tot.items():
        if val > top_v:
            top_v = val
            top_c = cn
    return top_c, top_v


def build_rpt_text(res_list, errs, rev, tot_disc, tot_tx, top_c, top_v, low):
    rpt = [
        "=== STORE REPORT ===",
        "Processed: " + str(len(res_list)) + " | Failed: " + str(len(errs)),
        "Revenue: " + f"{rev:.2f}" + " | Discounts: " + f"{tot_disc:.2f}" + " | Tax: " + f"{tot_tx:.2f}",
    ]
    if top_c is not None:
        rpt.append("Top Customer: " + top_c + " (" + f"{top_v:.2f}" + ")")
    if len(low) > 0:
        rpt.append("Low Stock Alerts:")
        for x in low:
            rpt.append(" - " + x)
    return "\n".join(rpt)


def proc_batch(ords, inv, thr=5):
    res_list = []
    errs = []
    rev = 0.0
    tot_disc = 0.0
    tot_tx = 0.0
    cust_tot = {}
    for o in ords:
        ct = o.get("tier", "REGULAR")
        r = proc_ord(o, inv, ct)
        if not r["ok"]:
            order_id = o["id"] if isinstance(o, dict) and "id" in o and "items" in o else None
            errs.append({"id": order_id, "err": r["err"]})
            continue
        res_list.append(r)
        rev = round(rev + r["tot"], 2)
        tot_disc = round(tot_disc + r["disc"], 2)
        tot_tx = round(tot_tx + r["tax"], 2)
        cn = r["cust"]
        cust_tot[cn] = round(cust_tot.get(cn, 0.0) + r["tot"], 2)
    low = chk_stk(inv, thr)
    top_c, top_v = find_top_cust(cust_tot)
    report_text = build_rpt_text(res_list, errs, rev, tot_disc, tot_tx, top_c, top_v, low)
    return {
        "processed": res_list,
        "errors": errs,
        "revenue": rev,
        "discounts": tot_disc,
        "tax": tot_tx,
        "top_customer": top_c,
        "low_stock": low,
        "report_text": report_text,
    }


def run_app():
    inv = {
        "KB1": {"name": "Keyboard", "price": 450.0, "qty": 10},
        "MS2": {"name": "Mouse", "price": 250.0, "qty": 4},
        "HD3": {"name": "HDMI Cable", "price": 150.0, "qty": 12},
    }
    ords = [
        {"id": 101, "customer": "Asha", "tier": "VIP", "items": [{"sku": "KB1", "qty": 2}, {"sku": "MS2", "qty": 1}]},
        {"id": 102, "customer": "Vikram", "tier": "REGULAR", "items": [{"sku": "HD3", "qty": 2}]},
        {"id": 103, "customer": "Neha", "tier": "GOLD", "items": [{"sku": "MS2", "qty": 10}]},
    ]
    out = proc_batch(ords, inv)
    print(out["report_text"])


if __name__ == "__main__":
    run_app()
