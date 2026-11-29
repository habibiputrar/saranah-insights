"""Prepare filtered CSV exports and review term frequencies."""
import re

import pandas as pd


def export_frame(page, result, branch, notices, detail):
    columns = {
        "ringkasan": ("lines", "order_id order_datetime branch_id menu_id menu_name category qty unit_price revenue cogs"),
        "penjualan": ("sales", "rank menu_id menu_name category qty revenue cogs"),
        "operasional": ("orders", "order_id order_datetime branch_id city service_type prep_time_min is_delayed"),
        "inventaris": ("stock", "date inventory_id item_name branch_id city unit unit_cost stock_qty min_stock shortage critical"),
        "keuangan": ("sales", "menu_id menu_name category qty revenue cogs"),
        "ulasan": ("reviews", "feedback_id order_id order_datetime city rating review_text"),
    }
    details = {
        ("operasional", "terlambat"): ("late", "order_id order_datetime branch_id city prep_time_min over_limit"),
        ("operasional", "okupansi"): ("high_occupancy", "date hour branch_id city occupied_min occupancy"),
        ("inventaris", "limbah"): ("high_waste", "inventory_id item_name branch_id city unit used_qty waste_qty fraction"),
        ("keuangan", "margin"): ("low_margin", "menu_id menu_name category selling_price food_cost margin"),
    }
    if (page, detail) in details:
        key, fields = details[page, detail]
        return result[key][fields.split()]
    if page == "peringatan":
        return pd.DataFrame([a[:5] for a in notices], columns=["masalah", "jumlah", "satuan", "pemicu", "tindakan"])
    if page == "cabang":
        index = pd.Index([branch], name="branch_id")
        return result["branch_sales"].drop(columns="city").reindex(index, fill_value=0).reset_index()
    key, fields = columns[page]
    frame = result[key][fields.split()].copy()
    if page == "keuangan":
        frame["margin"] = (frame.revenue - frame.cogs) / frame.revenue
    return frame


def review_terms(reviews):
    stop = set("ada agar akan atau bagi baru bisa buat dari dan dengan di ini itu jadi juga karena ke lagi lebih masih mau mereka pada para pernah saat saja sekali sudah saya tidak yang untuk waktu sampai tapi terasa pesanan datang rasanya cukup".split())
    tokens = reviews.review_text.str.lower().map(lambda x: set(re.findall(r"[^\W\d_]+", x)) - stop)
    counts = pd.Series([term for row in tokens for term in row], dtype="str").value_counts()
    terms = counts.rename_axis("kata").reset_index(name="ulasan")
    return terms.sort_values(["ulasan", "kata"], ascending=[False, True]).head(12)
