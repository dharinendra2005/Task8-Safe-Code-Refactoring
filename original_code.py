# Mini Store Order & Inventory System (Intentionally messy ~150-line baseline)

def proc_ord(o, inv, ct="REGULAR"):
    if not isinstance(o, dict) or "items" not in o or "id" not in o:
        return {"ok": False, "err": "bad order"}
    if len(o["items"]) == 0:
        return {"ok": False, "err": "empty items"}
    for itm in o["items"]:
        if "sku" not in itm or "qty" not in itm or itm["qty"] <= 0:
            return {"ok": False, "err": "bad item"}
        if itm["sku"] not in inv:
            return {"ok": False, "err": "missing sku: " + str(itm["sku"])}
        if inv[itm["sku"]]["qty"] < itm["qty"]:
            return {"ok": False, "err": "no stock: " + str(itm["sku"])}
    s = 0.0
    lines = []
    for itm in o["items"]:
        p = inv[itm["sku"]]["price"]
        q = itm["qty"]
        lt = round(p * q, 2)
        s = round(s + lt, 2)
        inv[itm["sku"]]["qty"] = inv[itm["sku"]]["qty"] - q
        lines.append(inv[itm["sku"]]["name"] + " x" + str(q) + " = " + f"{lt:.2f}")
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
    tx = round(sub_d * 0.18, 2)
    tot = round(sub_d + tx + sh, 2)
    pts = 0
    if ct == "VIP":
        pts = int(tot // 10) * 3
    elif ct == "GOLD":
        pts = int(tot // 10) * 2
    else:
        pts = int(tot // 10)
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


def proc_batch(ords, inv, thr=5):
    res_list = []
    errs = []
    rev = 0.0
    tot_disc = 0.0
    tot_tx = 0.0
    cust_tot = {}
    for o in ords:
        ct = o.get("tier", "REGULAR")
        if not isinstance(o, dict) or "items" not in o or "id" not in o:
            errs.append({"id": None, "err": "bad order"})
            continue
        if len(o["items"]) == 0:
            errs.append({"id": o["id"], "err": "empty items"})
            continue
        f = False
        msg = ""
        for itm in o["items"]:
            if "sku" not in itm or "qty" not in itm or itm["qty"] <= 0:
                f = True
                msg = "bad item"
                break
            if itm["sku"] not in inv:
                f = True
                msg = "missing sku: " + str(itm["sku"])
                break
            if inv[itm["sku"]]["qty"] < itm["qty"]:
                f = True
                msg = "no stock: " + str(itm["sku"])
                break
        if f:
            errs.append({"id": o["id"], "err": msg})
            continue
        r = proc_ord(o, inv, ct)
        if not r["ok"]:
            errs.append({"id": o["id"], "err": r["err"]})
            continue
        res_list.append(r)
        rev = round(rev + r["tot"], 2)
        tot_disc = round(tot_disc + r["disc"], 2)
        tot_tx = round(tot_tx + r["tax"], 2)
        cn = r["cust"]
        if cn in cust_tot:
            cust_tot[cn] = round(cust_tot[cn] + r["tot"], 2)
        else:
            cust_tot[cn] = r["tot"]
    low = []
    for k in sorted(inv.keys()):
        if inv[k]["qty"] <= thr:
            low.append(k + " (" + inv[k]["name"] + "): " + str(inv[k]["qty"]) + " left")
    top_c = None
    top_v = -1.0
    for cn, val in cust_tot.items():
        if val > top_v:
            top_v = val
            top_c = cn
    rpt = []
    rpt.append("=== STORE REPORT ===")
    rpt.append("Processed: " + str(len(res_list)) + " | Failed: " + str(len(errs)))
    rpt.append("Revenue: " + f"{rev:.2f}" + " | Discounts: " + f"{tot_disc:.2f}" + " | Tax: " + f"{tot_tx:.2f}")
    if top_c is not None:
        rpt.append("Top Customer: " + top_c + " (" + f"{top_v:.2f}" + ")")
    if len(low) > 0:
        rpt.append("Low Stock Alerts:")
        for x in low:
            rpt.append(" - " + x)
    return {
        "processed": res_list,
        "errors": errs,
        "revenue": rev,
        "discounts": tot_disc,
        "tax": tot_tx,
        "top_customer": top_c,
        "low_stock": low,
        "report_text": "\n".join(rpt),
    }


def chk_stk(inv, thr=5):
    low = []
    for k in sorted(inv.keys()):
        if inv[k]["qty"] <= thr:
            low.append(k + " (" + inv[k]["name"] + "): " + str(inv[k]["qty"]) + " left")
    return low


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
