"""Metrik dashboard dalam cakupan filter."""
from dataclasses import dataclass
from datetime import date

import pandas as pd

from src.config import LATE_LIMIT_MIN


@dataclass(frozen=True)
class Filters:
    start: date
    end: date
    branch: str = ""
    category: str = ""


def date_bounds(data):
    dates = data["orders"].order_datetime
    return dates.min().date(), dates.max().date()


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def in_period(dates, filters):
    return (dates >= pd.Timestamp(filters.start)) & (dates < pd.Timestamp(filters.end) + pd.Timedelta(days=1))


def analyze(data, filters):
    cities = data["branches"].set_index("branch_id").city
    lines = data["lines"]
    lines = lines[in_period(lines.order_datetime, filters)]
    if filters.branch:
        lines = lines[lines.branch_id.eq(filters.branch)]
    if filters.category:
        lines = lines[lines.category.eq(filters.category)]
    orders = data["orders"]
    orders = orders[orders.order_id.isin(lines.order_id.unique())].assign(city=lambda x: x.branch_id.map(cities))
    count = len(orders)
    late = orders[orders.is_delayed].assign(over_limit=lambda x: x.prep_time_min - LATE_LIMIT_MIN)
    late = late.sort_values(["prep_time_min", "order_id"], ascending=[False, True])

    sales = (lines.groupby(["menu_id", "menu_name", "category"], as_index=False)
             .agg(qty=("qty", "sum"), revenue=("revenue", "sum"), cogs=("cogs", "sum"))
             .sort_values(["qty", "menu_id"], ascending=[False, True]).reset_index(drop=True))
    sales.insert(0, "rank", sales.index + 1)
    branch_sales = (lines.groupby("branch_id").agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
                    .assign(city=lambda x: x.index.map(cities)))
    category_sales = lines.groupby("category").revenue.sum().sort_values(ascending=False)
    daily = (lines.groupby(lines.order_datetime.dt.normalize()).revenue.sum()
             .reindex(pd.date_range(filters.start, filters.end), fill_value=0))
    revenue, cost = int(lines.revenue.sum()), int(lines.cogs.sum())
    low_margin = data["menu_margin"]
    low_margin = low_margin[low_margin.low_margin & low_margin.menu_id.isin(sales.menu_id)].sort_values("margin")

    stock = data["inventory"]
    if filters.branch:
        stock = stock[stock.branch_id.eq(filters.branch)]
    if filters.category:
        menu_ids = data["menu_cost"].loc[data["menu_cost"].category.eq(filters.category), "menu_id"]
        ingredient_ids = data["recipes"].loc[data["recipes"].menu_id.isin(menu_ids), "item_id"]
        stock = stock[stock.item_id.isin(ingredient_ids)]
    ledger = data["inventory_ledger"]
    end_rows = ledger[ledger.date.eq(pd.Timestamp(filters.end))]
    stock = (stock.drop(columns=["stock_qty", "used_qty", "waste_qty"])
             .merge(end_rows[["inventory_id", "closing_stock"]], on="inventory_id", validate="one_to_one")
             .merge(data["ingredients"][["item_id", "unit_cost"]], on="item_id", validate="many_to_one")
             .rename(columns={"closing_stock": "stock_qty"}))
    stock["city"] = stock.branch_id.map(cities)
    stock["date"] = filters.end
    stock["shortage"] = (stock.min_stock - stock.stock_qty).clip(lower=0).round(3)
    stock["critical"] = stock.stock_qty.le(stock.min_stock)
    critical = stock[stock.critical].assign(relative=lambda x: x.stock_qty.div(x.min_stock.where(x.min_stock.gt(0))).fillna(0))
    critical = critical.sort_values(["relative", "inventory_id"])

    movement = ledger[in_period(ledger.date, filters)]
    branch_inventory = data["inventory"]
    if filters.branch:
        branch_inventory = branch_inventory[branch_inventory.branch_id.eq(filters.branch)]
    waste = (movement.groupby("inventory_id", as_index=False)[["used_qty", "waste_qty"]].sum()
             .merge(branch_inventory[["inventory_id", "item_id", "item_name", "branch_id", "unit"]], on="inventory_id")
             .merge(data["ingredients"][["item_id", "unit_cost"]], on="item_id"))
    waste["city"] = waste.branch_id.map(cities)
    waste["fraction"] = waste.waste_qty.div(waste.used_qty.where(waste.used_qty.gt(0)))
    high_waste = waste[waste.fraction.gt(.05)].sort_values("fraction", ascending=False)

    occupancy = data["occupancy"]
    occupancy = occupancy[occupancy.date.between(filters.start, filters.end)]
    if filters.branch:
        occupancy = occupancy[occupancy.branch_id.eq(filters.branch)]
    occupancy = occupancy.assign(city=lambda x: x.branch_id.map(cities))
    capacity = occupancy.branch_id.map(data["tables"].groupby("branch_id").size()) * 60
    high_occupancy = occupancy[occupancy.occupancy.gt(.85)].sort_values("occupancy", ascending=False)

    reviews = data["feedback"].merge(orders[["order_id", "city", "order_datetime"]], on="order_id", validate="one_to_one")
    return dict(
        lines=lines, orders=orders, count=count, late=late, delay_share=ratio(len(late), count),
        prep=orders.prep_time_min.mean() if count else None, sales=sales, revenue=revenue,
        cost=cost, margin=ratio(revenue - cost, revenue), aov=ratio(revenue, count),
        daily=daily, branch_sales=branch_sales, category_sales=category_sales, low_margin=low_margin,
        stock=stock, critical=critical, high_waste=high_waste, high_occupancy=high_occupancy,
        waste_share=ratio((waste.waste_qty * waste.unit_cost).sum(), (waste.used_qty * waste.unit_cost).sum()),
        occupancy_share=ratio(occupancy.occupied_min.sum(), capacity.sum()),
        reviews=reviews, rating=reviews.rating.mean() if len(reviews) else None,
        coverage=ratio(reviews.order_id.nunique(), count),
    )


def alerts(result, filters):
    late, critical, margin = result["late"], result["critical"], result["low_margin"]
    waste, occupancy, reviews = result["high_waste"], result["high_occupancy"], result["reviews"]
    return [
        (title, len(rows), unit, rule, action, page, anchor)
        for title, rows, unit, rule, action, page, anchor, active in [
            ("Pesanan terlambat", late, "pesanan", "Terlambat > 20 menit. Pemicu > 10%.",
             "Dahulukan pesanan dengan waktu tunggu terlama.", "operasional", "terlambat",
             (result["delay_share"] or 0) > .10),
            ("Stok menipis", critical, "bahan–cabang", f"Stok ≤ minimum pada {filters.end:%d/%m/%Y}.",
             "Isi ulang bahan hingga batas minimum.", "inventaris", "stok", True),
            ("Margin menu rendah", margin, "menu", "Margin per porsi di bawah 25%.",
             "Tinjau harga jual atau biaya bahan per porsi.", "keuangan", "margin", True),
            ("Bahan terbuang tinggi", waste, "bahan–cabang", "Bahan terbuang > 5% dari pemakaian; semua kategori.",
             "Kurangi persiapan awal bahan dengan rasio tertinggi.", "inventaris", "limbah", True),
            ("Okupansi tinggi", occupancy, "jam–cabang", "Okupansi > 85%; semua kategori.",
             "Siapkan staf untuk jam dengan okupansi tertinggi.", "operasional", "okupansi", True),
            ("Rating rendah", reviews, "ulasan", "Rating rata-rata di bawah 4 dari 5.",
             "Tinjau ulasan dengan rating terendah.", "ulasan", "ulasan", (result["rating"] or 5) < 4),
        ] if active and len(rows)
    ]
