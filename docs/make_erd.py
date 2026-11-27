"""Membuat ERD (docs/ERD.png dan docs/ERD.svg) dengan Graphviz. Jalankan: python docs/make_erd.py"""
import subprocess
from pathlib import Path

OUT = Path(__file__).parent
TABLES = {
    "branches": [("PK", "branch_id"), ("", "branch_name"), ("", "city"), ("", "address"), ("", "latitude"), ("", "longitude")],
    "tables": [("PK", "table_id"), ("FK", "branch_id"), ("", "table_no"), ("", "capacity")],
    "orders": [("PK", "order_id"), ("FK", "branch_id"), ("FK", "table_id"), ("", "order_datetime"), ("", "service_type"),
               ("", "payment_method"), ("", "total_amount"), ("", "prep_time_min"), ("", "dine_duration_min")],
    "order_items": [("PK", "order_item_id"), ("FK", "order_id"), ("FK", "menu_id"), ("", "qty"), ("", "unit_price")],
    "menu_cost": [("PK", "menu_id"), ("", "menu_name"), ("", "category"), ("", "station"), ("", "selling_price"), ("", "food_cost")],
    "feedback": [("PK", "feedback_id"), ("FK", "order_id"), ("", "rating"), ("", "review_text")],
    "recipes": [("PK,FK", "menu_id"), ("PK,FK", "item_id"), ("", "qty_per_portion")],
    "ingredients": [("PK", "item_id"), ("", "item_name"), ("", "unit"), ("", "unit_cost")],
    "inventory": [("PK", "inventory_id"), ("FK", "item_id"), ("FK", "branch_id"), ("", "item_name"), ("", "unit"),
                  ("", "stock_qty"), ("", "min_stock"), ("", "used_qty"), ("", "waste_qty")],
    "inventory_ledger": [("PK", "ledger_id"), ("FK", "inventory_id"), ("", "date"), ("", "opening_stock"),
                         ("", "purchase_qty"), ("", "used_qty"), ("", "waste_qty"), ("", "closing_stock")],
}
EXTRA = {"recipes", "ingredients", "inventory_ledger"}
RELATIONS = [  # (anak, induk, label)
    ("tables", "branches", "N : 1"), ("orders", "branches", "N : 1"), ("orders", "tables", "N : 0..1"),
    ("order_items", "orders", "N : 1"), ("order_items", "menu_cost", "N : 1"), ("feedback", "orders", "0..1 : 1"),
    ("recipes", "menu_cost", "N : 1"), ("recipes", "ingredients", "N : 1"), ("inventory", "ingredients", "N : 1"),
    ("inventory", "branches", "N : 1"), ("inventory_ledger", "inventory", "N : 1"),
]


def node(name, cols):
    head = "#C39622" if name in EXTRA else "#02401A"
    rows = "".join(f'<TR><TD ALIGN="LEFT" WIDTH="38"><FONT POINT-SIZE="9" COLOR="#B45309">{k or "&nbsp;"}</FONT></TD>'
                   f'<TD ALIGN="LEFT">{c}</TD></TR>' for k, c in cols)
    return (f'{name} [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="#5F6B66">'
            f'<TR><TD COLSPAN="2" BGCOLOR="{head}"><FONT COLOR="white"><B>{name}</B></FONT></TD></TR>{rows}</TABLE>>];')


dot = ['digraph ERD {', 'rankdir=LR; splines=true; nodesep=0.5; ranksep=1.1; bgcolor="white";',
       'node [shape=plain, fontname="Helvetica", fontsize=11];', 'edge [fontname="Helvetica", fontsize=9, color="#5F6B66"];']
dot += [node(n, c) for n, c in TABLES.items()]
dot += [f'{a} -> {b} [label="{lbl}", arrowhead=normal];' for a, b, lbl in RELATIONS]
dot.append("}")
src = OUT / "erd.dot"
src.write_text("\n".join(dot), encoding="utf-8")
for fmt in ("png", "svg"):
    subprocess.run(["dot", f"-T{fmt}", "-Gdpi=130", str(src), "-o", str(OUT / f"ERD.{fmt}")], check=True)
print("ERD dibuat di", OUT)
