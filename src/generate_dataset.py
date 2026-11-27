"""Titik masuk pembangkit dataset SARANAH.

Jalankan dari folder proyek:
    python -m src.generate_dataset
    python -m src.generate_dataset --no-dirty     # tanpa masalah kualitas data
"""
import argparse
from pathlib import Path

import numpy as np

from . import config as cfg
from . import inject_dirty, master_data, simulate_feedback, simulate_inventory, simulate_orders

DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


def build_all(seed=cfg.SEED, dirty=True):
    rng = np.random.default_rng(seed)
    branches = master_data.build_branches()
    tables = master_data.build_tables()
    ingredients = master_data.build_ingredients()
    recipes = master_data.build_recipes()
    menu_cost = master_data.build_menu_cost(recipes, ingredients)

    records, lost = simulate_orders.simulate(rng, tables)
    orders, items, context = simulate_orders.build_order_tables(records, menu_cost)
    feedback = simulate_feedback.simulate(rng, orders, context)
    inventory, ledger = simulate_inventory.simulate(rng, orders, items, recipes, ingredients)

    dirty_log = None
    if dirty:
        orders, feedback, dirty_log = inject_dirty.inject(rng, orders, feedback)

    data = {"branches": branches, "menu_cost": menu_cost, "orders": orders, "order_items": items,
            "tables": tables, "inventory": inventory, "feedback": feedback,
            "ingredients": ingredients, "recipes": recipes, "inventory_ledger": ledger}
    return data, dirty_log, sum(lost.values())


def save_all(data, dirty_log, out_dir=cfg.RAW_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, df in data.items():
        df = df.copy()
        if name == "orders":
            df["order_datetime"] = df["order_datetime"].dt.strftime(DATETIME_FMT)
            df["dine_duration_min"] = df["dine_duration_min"].astype("Int64")
        if name == "feedback":
            df["rating"] = df["rating"].astype("Int64")
        df.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")
    log_path = out_dir / "dirty_injection_log.csv"
    if dirty_log is not None:
        dirty_log.to_csv(log_path, index=False, encoding="utf-8")
    elif log_path.exists():
        log_path.unlink()


def main():
    parser = argparse.ArgumentParser(description="Bangkitkan dataset sintetis SARANAH")
    parser.add_argument("--seed", type=int, default=cfg.SEED)
    parser.add_argument("--no-dirty", action="store_true", help="jangan sisipkan data kotor")
    parser.add_argument("--out", default=str(cfg.RAW_DIR))
    args = parser.parse_args()

    data, dirty_log, lost = build_all(args.seed, dirty=not args.no_dirty)
    save_all(data, dirty_log, Path(args.out))
    print(f"Seed {args.seed}, selesai. Calon pelanggan dine-in yang batal karena meja penuh: {lost}")
    for name, df in data.items():
        print(f"  {name:17s} {len(df):>7,} baris  {df.shape[1]} kolom")
    if dirty_log is not None:
        print(f"  dirty_injection_log {len(dirty_log):>6,} baris")


if __name__ == "__main__":
    main()
