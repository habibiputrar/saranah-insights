"""Riwayat stok harian dan ringkasan inventaris per bahan dan cabang."""
import numpy as np
import pandas as pd

from . import config as cfg

REORDER_FACTOR = 1.25          # pesan ulang saat stok <= 1,25 x stok minimum
REVIEW_DAYS = 2.0              # target stok = minimum + kebutuhan 2 hari
CRITICAL_STOP_DAY = 26         # pasangan kritis tidak memesan ulang setelah hari ke-26


def _round_qty(value, unit, up=False):
    if unit in cfg.INT_UNITS:
        return float(np.ceil(value) if up else np.round(value))
    return round(float(value), 3)


def daily_usage(orders, items, recipes):
    base = orders[["order_id", "branch_id", "order_datetime"]].copy()
    base["date"] = base["order_datetime"].dt.date
    x = items.merge(base, on="order_id").merge(recipes, on="menu_id")
    x["used"] = x["qty"] * x["qty_per_portion"]
    return x.groupby(["branch_id", "item_id", "date"])["used"].sum()


def simulate(rng, orders, items, recipes, ingredients):
    usage = daily_usage(orders, items, recipes)
    dates = [pd.Timestamp(cfg.START_DATE) + pd.Timedelta(days=i) for i in range(cfg.N_DAYS)]
    meta = {cfg.ING_ID[n]: (waste, cover) for n, _u, _c, waste, cover in cfg.INGREDIENTS}
    ing = ingredients.set_index("item_id")

    pairs = [(b["branch_id"], item_id) for b in cfg.BRANCHES for item_id in ing.index]
    critical = {pairs[i] for i in rng.choice(len(pairs), cfg.N_CRITICAL_PAIRS, replace=False)}

    inv_rows, ledger_rows = [], []
    inv_no, led_no = 0, 0
    for branch_id, item_id in pairs:
        unit = ing.loc[item_id, "unit"]
        waste_rate, cover = meta[item_id]
        waste_rate *= cfg.BRANCH_PROFILE[branch_id]["waste_mult"]
        used_series = [float(usage.get((branch_id, item_id, d.date()), 0.0)) for d in dates]
        avg_daily = float(np.mean(used_series))
        min_stock = max(_round_qty(avg_daily * cover, unit, up=True), 1.0 if unit in cfg.INT_UNITS else 0.1)
        is_critical = (branch_id, item_id) in critical
        reorder_point = min_stock * (0.7 if is_critical else REORDER_FACTOR)
        target = min_stock + REVIEW_DAYS * avg_daily

        stock = _round_qty(min_stock + 2.0 * avg_daily, unit, up=True)
        arriving = 0.0
        inv_no += 1
        inv_id = f"INV-{inv_no:03d}"
        total_used = total_waste = 0.0

        for day_idx, (day, used_raw) in enumerate(zip(dates, used_series)):
            used = round(used_raw, 3)
            waste = used * waste_rate * rng.gamma(2.0, 0.5)
            if waste_rate >= 0.07 and rng.random() < 0.04:
                waste += avg_daily * rng.uniform(0.3, 1.0)
            waste = _round_qty(waste, unit)

            opening = stock
            purchase = arriving
            arriving = 0.0
            if opening + purchase < used + waste:
                purchase += _round_qty(used + waste - opening - purchase + 0.25 * avg_daily, unit, up=True)
            closing = round(opening + purchase - used - waste, 3)

            if closing <= reorder_point and not (is_critical and day_idx >= CRITICAL_STOP_DAY):
                arriving = _round_qty(max(target - closing, 0), unit, up=True)

            led_no += 1
            ledger_rows.append({"ledger_id": f"LDG-{led_no:05d}", "date": day.date(), "inventory_id": inv_id,
                                "opening_stock": opening, "purchase_qty": _round_qty(purchase, unit),
                                "used_qty": used, "waste_qty": waste, "closing_stock": closing})
            total_used += used
            total_waste += waste
            stock = closing

        inv_rows.append({"inventory_id": inv_id, "item_id": item_id, "item_name": ing.loc[item_id, "item_name"],
                         "branch_id": branch_id, "unit": unit, "stock_qty": stock, "min_stock": min_stock,
                         "used_qty": round(total_used, 3), "waste_qty": round(total_waste, 3)})
    return pd.DataFrame(inv_rows), pd.DataFrame(ledger_rows)
