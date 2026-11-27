"""Tabel master: cabang, meja, menu, bahan baku, dan resep."""
import pandas as pd

from . import config as cfg


def build_branches():
    cols = ["branch_id", "branch_name", "city", "address", "latitude", "longitude"]
    return pd.DataFrame(cfg.BRANCHES)[cols]


def build_tables():
    rows = []
    for branch in cfg.BRANCHES:
        bid = branch["branch_id"]
        no = 1
        for capacity, count in cfg.TABLE_LAYOUT[bid].items():
            for _ in range(count):
                rows.append({"table_id": f"{bid.replace('-', '')}-T{no:02d}", "branch_id": bid,
                             "table_no": no, "capacity": capacity})
                no += 1
        assert no - 1 == branch["n_tables"], f"jumlah meja {bid} tidak sesuai"
    return pd.DataFrame(rows)


def build_ingredients():
    rows = [{"item_id": cfg.ING_ID[name], "item_name": name, "unit": unit, "unit_cost": cost}
            for name, unit, cost, _waste, _cover in cfg.INGREDIENTS]
    return pd.DataFrame(rows)


def build_recipes():
    rows = []
    for menu_name, parts in cfg.RECIPES.items():
        for ing_name, qty in parts:
            rows.append({"menu_id": cfg.MENU_ID[menu_name], "item_id": cfg.ING_ID[ing_name],
                         "qty_per_portion": qty})
    return pd.DataFrame(rows)


def build_menu_cost(recipes, ingredients):
    """food_cost dihitung dari resep x harga bahan, dibulatkan ke Rp50 terdekat."""
    cost = recipes.merge(ingredients[["item_id", "unit_cost"]], on="item_id")
    cost["line_cost"] = cost["qty_per_portion"] * cost["unit_cost"]
    per_menu = cost.groupby("menu_id")["line_cost"].sum()
    rows = []
    for name, category, station, price, _pop, _role in cfg.MENU:
        mid = cfg.MENU_ID[name]
        food_cost = int(round(per_menu[mid] / 50.0) * 50)
        rows.append({"menu_id": mid, "menu_name": name, "category": category, "station": station,
                     "selling_price": price, "food_cost": food_cost})
    return pd.DataFrame(rows)
