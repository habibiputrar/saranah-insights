"""Baca dan periksa sumber dashboard."""
from functools import lru_cache

import numpy as np
import pandas as pd

from src import config, metrics
from src.validate_dataset import (
    Report, TABLES, check_amounts, check_inventory, check_keys, check_quality, check_time,
)

NUMERIC = {
    "branches": "latitude longitude",
    "orders": "total_amount prep_time_min dine_duration_min",
    "order_items": "qty unit_price",
    "menu_cost": "selling_price food_cost",
    "ingredients": "unit_cost",
    "recipes": "qty_per_portion",
    "inventory": "stock_qty min_stock used_qty waste_qty",
    "inventory_ledger": "opening_stock purchase_qty used_qty waste_qty closing_stock",
    "tables": "table_no capacity",
    "feedback": "rating",
}


TEXT = {
    "branches": "branch_id branch_name city address",
    "orders": "order_id branch_id table_id order_datetime service_type payment_method",
    "order_items": "order_item_id order_id menu_id",
    "menu_cost": "menu_id menu_name category station",
    "ingredients": "item_id item_name unit",
    "recipes": "menu_id item_id",
    "inventory": "inventory_id item_id item_name branch_id unit",
    "inventory_ledger": "ledger_id date inventory_id",
    "tables": "table_id branch_id",
    "feedback": "feedback_id order_id review_text",
}


class DataError(ValueError):
    pass


@lru_cache(maxsize=1)
def load_data(directory=config.CLEAN_DIR):
    data = {}
    for name in TABLES:
        try:
            frame = pd.read_csv(directory / f"{name}.csv", dtype=dict.fromkeys(TEXT[name].split(), "string[python]"))
            missing = set(TEXT[name].split()) - set(frame.columns)
            if missing:
                raise ValueError("kolom berikut tidak ada " + ", ".join(sorted(missing)))
            for column in NUMERIC[name].split():
                values = pd.to_numeric(frame[column], errors="raise")
                if not np.isfinite(values.dropna()).all():
                    raise ValueError(f"{column} berisi angka tidak terbatas")
                frame[column] = values
            data[name] = frame
        except (OSError, ValueError, KeyError) as error:
            raise DataError(f"Periksa {name}.csv di data/clean ({error}).") from error

    try:
        report = Report(strict=True)
        for validate in (check_keys, check_quality, check_amounts, check_time, check_inventory):
            validate(report, data)
            failures = [label for _, label, status, _ in report.rows if status == "GAGAL"]
            if failures:
                raise DataError("CSV tidak konsisten. " + "; ".join(failures[:3]))
        orders = data["orders"]
        orders["order_datetime"] = pd.to_datetime(orders["order_datetime"])
        ledger = data["inventory_ledger"]
        ledger["date"] = pd.to_datetime(ledger["date"])
        pairs = ["date", "inventory_id"]
        if (orders.empty or len(data["branches"]) != 3 or ledger.duplicated(pairs).any()
                or ledger.groupby("date")["inventory_id"].nunique().ne(len(data["inventory"])).any()
                or not pd.date_range(orders.order_datetime.min().normalize(),
                                     orders.order_datetime.max().normalize()).isin(ledger.date).all()):
            raise DataError("Periksa jumlah cabang, transaksi, dan kelengkapan riwayat stok harian.")

        data["orders"] = metrics.add_delay_flag(orders)
        data["lines"] = metrics.order_lines(orders, data["order_items"], data["menu_cost"])
        data["menu_margin"] = metrics.add_margin(data["menu_cost"])
        data["occupancy"] = metrics.occupancy_hourly(orders, data["tables"])
        return data
    except DataError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
        raise DataError(f"Struktur atau nilai CSV tidak valid ({error}).") from error
