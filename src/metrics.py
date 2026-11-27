"""Fungsi perhitungan KPI dan metrik turunan. Dipakai bersama oleh notebook dan skrip validasi."""
import numpy as np
import pandas as pd

from . import config as cfg


def add_margin(menu_cost):
    out = menu_cost.copy()
    out["margin"] = (out["selling_price"] - out["food_cost"]) / out["selling_price"]
    out["low_margin"] = out["margin"] < 0.25
    return out


def order_lines(orders, items, menu_cost):
    """Satu baris per item pesanan lengkap dengan cabang, waktu, nama menu, dan biaya bahan."""
    cols = ["order_id", "branch_id", "order_datetime", "service_type"]
    m = menu_cost[["menu_id", "menu_name", "category", "station", "food_cost"]]
    lines = items.merge(orders[cols], on="order_id").merge(m, on="menu_id")
    lines["revenue"] = lines["qty"] * lines["unit_price"]
    lines["cogs"] = lines["qty"] * lines["food_cost"]
    return lines


def add_delay_flag(orders, limit=cfg.LATE_LIMIT_MIN):
    out = orders.copy()
    out["is_delayed"] = out["prep_time_min"] > limit
    return out


def occupancy_hourly(orders, tables, open_hour=cfg.OPEN_HOUR, close_hour=cfg.CLOSE_HOUR):
    """Okupansi meja per cabang, tanggal, dan jam: menit meja terisi / (jumlah meja x 60)."""
    n_tables = tables.groupby("branch_id").size()
    dine = orders[(orders["service_type"] == "dine-in") & orders["dine_duration_min"].notna()]
    starts = pd.to_datetime(dine["order_datetime"])
    ends = starts + pd.to_timedelta(dine["dine_duration_min"], unit="m")
    acc = {}
    for bid, s, e in zip(dine["branch_id"], starts, ends):
        t = s.floor("h")
        while t < e:
            overlap = (min(e, t + pd.Timedelta(hours=1)) - max(s, t)).total_seconds() / 60
            acc[(bid, t)] = acc.get((bid, t), 0.0) + overlap
            t += pd.Timedelta(hours=1)
    rows = []
    days = pd.date_range(pd.Timestamp(orders["order_datetime"].min()).normalize(),
                         pd.Timestamp(orders["order_datetime"].max()).normalize())
    for bid in n_tables.index:
        for day in days:
            for hour in range(open_hour, close_hour):
                t = day + pd.Timedelta(hours=hour)
                rows.append({"branch_id": bid, "date": day.date(), "hour": hour, "weekday": day.dayofweek,
                             "occupied_min": acc.get((bid, t), 0.0),
                             "occupancy": acc.get((bid, t), 0.0) / (n_tables[bid] * 60)})
    return pd.DataFrame(rows)


def inventory_value(inventory, ingredients):
    inv = inventory.merge(ingredients[["item_id", "unit_cost"]], on="item_id")
    inv["used_value"] = inv["used_qty"] * inv["unit_cost"]
    inv["waste_value"] = inv["waste_qty"] * inv["unit_cost"]
    inv["waste_pct"] = inv["waste_qty"] / inv["used_qty"].replace(0, np.nan)
    inv["is_critical"] = inv["stock_qty"] <= inv["min_stock"]
    return inv


def kpi_summary(orders, items, menu_cost, tables, inventory, ingredients, feedback=None):
    """Tujuh KPI pada Tabel 6 laporan, dihitung untuk seluruh data yang diberikan."""
    lines = order_lines(orders, items, menu_cost)
    revenue = orders["total_amount"].sum()
    occ = occupancy_hourly(orders, tables)
    n_tables = tables.groupby("branch_id").size()
    capacity_min = n_tables.sum() * 60 * (cfg.CLOSE_HOUR - cfg.OPEN_HOUR) * occ["date"].nunique()
    inv = inventory_value(inventory, ingredients)
    kpi = {
        "Total Revenue (Rp)": int(revenue),
        "Total Orders": int(orders["order_id"].nunique()),
        "Avg. Preparation Time (menit)": round(orders["prep_time_min"].mean(), 2),
        "Delayed Orders (%)": round((orders["prep_time_min"] > cfg.LATE_LIMIT_MIN).mean() * 100, 2),
        "Occupancy Rate (%)": round(occ["occupied_min"].sum() / capacity_min * 100, 2),
        "Profit Margin (%)": round((lines["revenue"].sum() - lines["cogs"].sum()) / lines["revenue"].sum() * 100, 2),
        "Food Waste (% nilai)": round(inv["waste_value"].sum() / inv["used_value"].sum() * 100, 2),
    }
    if feedback is not None and len(feedback):
        kpi["Rata-rata Rating"] = round(feedback["rating"].mean(), 2)
    return kpi
