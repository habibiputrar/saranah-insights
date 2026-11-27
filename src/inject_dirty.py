"""Menyisipkan masalah kualitas data dalam jumlah kecil pada data mentah.

Kunci primer dan kunci asing tidak disentuh, jadi relasi antar tabel tetap valid.
Setiap perubahan dicatat di log supaya hasil pembersihan bisa dicocokkan.
"""
import numpy as np
import pandas as pd

from . import config as cfg

PAYMENT_VARIANTS = {"QRIS": ["qris", "QRIS ", " Qris"], "Tunai": ["tunai", "TUNAI", "Tunai "],
                    "Kartu Debit": ["kartu debit", "Debit", "KARTU DEBIT"],
                    "Dompet Digital": ["dompet digital", "Dompet digital"]}
SERVICE_VARIANTS = {"dine-in": ["Dine-in", "DINE-IN"], "takeaway": ["Takeaway", "takeaway "],
                    "delivery": ["Delivery", "delivery "]}


def _sample(rng, index, rate, minimum=3):
    n = max(minimum, int(round(len(index) * rate)))
    return rng.choice(index, size=min(n, len(index)), replace=False)


def inject(rng, orders, feedback, rate=cfg.DIRTY_RATE):
    orders, feedback = orders.copy(), feedback.copy()
    orders["prep_time_min"] = orders["prep_time_min"].astype("float64")
    orders["dine_duration_min"] = orders["dine_duration_min"].astype("float64")
    log = []

    def note(table, key, column, issue, before, after):
        log.append({"table": table, "row_key": key, "column": column, "issue": issue,
                    "original_value": before, "injected_value": after})

    for i in _sample(rng, orders.index, rate * 0.8):
        note("orders", orders.at[i, "order_id"], "prep_time_min", "nilai kosong", orders.at[i, "prep_time_min"], "")
        orders.at[i, "prep_time_min"] = np.nan

    pool = orders.index[orders["prep_time_min"].notna()]
    for i in _sample(rng, pool, rate * 0.5):
        before = orders.at[i, "prep_time_min"]
        after = float(rng.choice([-5.0, 0.0, round(before * 8, 1), 240.0]))
        note("orders", orders.at[i, "order_id"], "prep_time_min", "outlier tidak wajar", before, after)
        orders.at[i, "prep_time_min"] = after

    dine = orders.index[orders["service_type"] == "dine-in"]
    for i in _sample(rng, dine, rate * 0.5):
        note("orders", orders.at[i, "order_id"], "dine_duration_min", "nilai kosong",
             orders.at[i, "dine_duration_min"], "")
        orders.at[i, "dine_duration_min"] = np.nan

    for i in _sample(rng, orders.index, rate * 1.6):
        before = orders.at[i, "payment_method"]
        after = str(rng.choice(PAYMENT_VARIANTS[before]))
        note("orders", orders.at[i, "order_id"], "payment_method", "format tidak konsisten", before, after)
        orders.at[i, "payment_method"] = after

    for i in _sample(rng, orders.index, rate * 0.8):
        before = orders.at[i, "service_type"]
        if before in SERVICE_VARIANTS and orders.at[i, "payment_method"] == orders.at[i, "payment_method"].strip():
            after = str(rng.choice(SERVICE_VARIANTS[before]))
            note("orders", orders.at[i, "order_id"], "service_type", "format tidak konsisten", before, after)
            orders.at[i, "service_type"] = after

    feedback["rating"] = feedback["rating"].astype("float64")
    for i in _sample(rng, feedback.index, rate * 0.6):
        note("feedback", feedback.at[i, "feedback_id"], "rating", "nilai kosong", feedback.at[i, "rating"], "")
        feedback.at[i, "rating"] = np.nan
    for i in _sample(rng, feedback.index, rate * 1.5):
        before = feedback.at[i, "review_text"]
        after = "  " + before.upper() + " " if rng.random() < 0.5 else "  " + before
        note("feedback", feedback.at[i, "feedback_id"], "review_text", "format tidak konsisten", before, after)
        feedback.at[i, "review_text"] = after

    return orders, feedback, pd.DataFrame(log)
