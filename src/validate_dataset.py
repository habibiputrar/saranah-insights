"""Validasi dataset SARANAH.

    python -m src.validate_dataset                       # periksa data/raw
    python -m src.validate_dataset --dir data/clean --strict
Status: OK, TEMUAN (masalah kualitas data, tidak diubah), GAGAL (relasi atau perhitungan tidak konsisten).
Dengan --strict, TEMUAN dianggap GAGAL. Kode keluar 1 jika ada GAGAL.
"""
import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfg
from . import metrics

TABLES = ["branches", "menu_cost", "orders", "order_items", "tables", "inventory", "feedback",
          "ingredients", "recipes", "inventory_ledger"]
PRIMARY_KEYS = {
    "branches": ["branch_id"], "menu_cost": ["menu_id"], "orders": ["order_id"],
    "order_items": ["order_item_id"], "tables": ["table_id"], "inventory": ["inventory_id"],
    "feedback": ["feedback_id"], "ingredients": ["item_id"], "recipes": ["menu_id", "item_id"],
    "inventory_ledger": ["ledger_id"],
}
FOREIGN_KEYS = [
    ("tables", "branch_id", "branches", "branch_id"),
    ("orders", "branch_id", "branches", "branch_id"),
    ("orders", "table_id", "tables", "table_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "menu_id", "menu_cost", "menu_id"),
    ("feedback", "order_id", "orders", "order_id"),
    ("inventory", "branch_id", "branches", "branch_id"),
    ("inventory", "item_id", "ingredients", "item_id"),
    ("recipes", "menu_id", "menu_cost", "menu_id"),
    ("recipes", "item_id", "ingredients", "item_id"),
    ("inventory_ledger", "inventory_id", "inventory", "inventory_id"),
]
SERVICE_TYPES = {"dine-in", "takeaway", "delivery"}
PAYMENTS = {"Tunai", "QRIS", "Kartu Debit", "Dompet Digital"}


class Report:
    def __init__(self, strict):
        self.rows, self.strict = [], strict

    def add(self, section, check, status, detail=""):
        if status == "TEMUAN" and self.strict:
            status = "GAGAL"
        self.rows.append((section, check, status, detail))

    def ok(self, section, check, detail=""):
        self.add(section, check, "OK", detail)

    def result(self, section, check, passed, detail="", warn=False):
        self.add(section, check, "OK" if passed else ("TEMUAN" if warn else "GAGAL"), detail)

    def failed(self):
        return sum(1 for r in self.rows if r[2] == "GAGAL")

    def render(self):
        lines, current = [], None
        for section, check, status, detail in self.rows:
            if section != current:
                lines += ["", f"[{section}]"]
                current = section
            lines.append(f"  {status:<7} {check}" + (f"  ->  {detail}" if detail else ""))
        counts = {s: sum(1 for r in self.rows if r[2] == s) for s in ("OK", "TEMUAN", "GAGAL")}
        lines += ["", f"Ringkasan: {counts['OK']} OK, {counts['TEMUAN']} temuan, {counts['GAGAL']} gagal"]
        return "\n".join(lines)


def load(directory):
    return {name: pd.read_csv(Path(directory) / f"{name}.csv", encoding="utf-8") for name in TABLES}


def check_counts(rep, d):
    s = "1. Jumlah baris"
    for name in TABLES:
        rep.ok(s, name, f"{len(d[name]):,} baris, {d[name].shape[1]} kolom")
    rep.result(s, "orders minimal 1.500", len(d["orders"]) >= 1500, f"{len(d['orders']):,}")
    rep.result(s, "jumlah cabang = 3", len(d["branches"]) == 3)
    per_branch = d["tables"].groupby("branch_id").size().to_dict()
    expected = {b["branch_id"]: b["n_tables"] for b in cfg.BRANCHES}
    rep.result(s, "jumlah meja per cabang 25 / 20 / 15", per_branch == expected, str(per_branch))
    rep.result(s, "jumlah menu sekitar 30", 28 <= len(d["menu_cost"]) <= 32, str(len(d["menu_cost"])))


def check_keys(rep, d):
    s = "2. Primary key dan foreign key"
    for name, cols in PRIMARY_KEYS.items():
        dup = int(d[name].duplicated(subset=cols).sum())
        nul = int(d[name][cols].isna().any(axis=1).sum())
        rep.result(s, f"PK {name}({', '.join(cols)})", dup == 0 and nul == 0, f"duplikat {dup}, kosong {nul}")
    for child, ccol, parent, pcol in FOREIGN_KEYS:
        values = d[child][ccol].dropna()
        bad = int((~values.isin(d[parent][pcol])).sum())
        rep.result(s, f"FK {child}.{ccol} -> {parent}.{pcol}", bad == 0, f"tidak valid {bad}")
    no_items = int((~d["orders"]["order_id"].isin(d["order_items"]["order_id"])).sum())
    rep.result(s, "setiap transaksi punya minimal 1 item", no_items == 0, f"tanpa item {no_items}")


def check_quality(rep, d):
    s = "3. Nilai kosong, tipe data, dan format"
    o, f = d["orders"], d["feedback"]
    unexpected = {
        "orders.prep_time_min": int(o["prep_time_min"].isna().sum()),
        "orders.dine_duration_min (dine-in)": int(o.loc[o["service_type"].str.strip().str.lower() == "dine-in",
                                                        "dine_duration_min"].isna().sum()),
        "feedback.rating": int(f["rating"].isna().sum()),
        "feedback.review_text": int(f["review_text"].isna().sum()),
    }
    for name, df in d.items():
        for col in df.columns:
            if name in ("orders", "feedback") and f"{name}.{col}" in ("orders.prep_time_min", "orders.dine_duration_min",
                                                                       "orders.table_id", "feedback.rating"):
                continue
            n = int(df[col].isna().sum())
            if n:
                unexpected[f"{name}.{col}"] = n
    for label, n in unexpected.items():
        rep.result(s, f"nilai kosong {label}", n == 0, f"{n} baris", warn=True)

    structural_null = o[~o["service_type"].str.strip().str.lower().eq("dine-in")]
    rep.result(s, "non dine-in tidak memakai meja", structural_null["table_id"].isna().all() and
               structural_null["dine_duration_min"].isna().all())
    dine = o[o["service_type"].str.strip().str.lower().eq("dine-in")]
    rep.result(s, "dine-in selalu punya table_id", dine["table_id"].notna().all())

    ts = pd.to_datetime(o["order_datetime"], errors="coerce")
    rep.result(s, "order_datetime bisa dibaca sebagai waktu", ts.notna().all(), f"gagal {int(ts.isna().sum())}")
    for col in ("total_amount", "prep_time_min", "dine_duration_min"):
        coerced = pd.to_numeric(o[col], errors="coerce")
        rep.result(s, f"orders.{col} numerik", int((coerced.isna() & o[col].notna()).sum()) == 0)
    bad_service = int((~o["service_type"].isin(SERVICE_TYPES)).sum())
    bad_pay = int((~o["payment_method"].isin(PAYMENTS)).sum())
    rep.result(s, "service_type sesuai nilai baku", bad_service == 0, f"{bad_service} baris", warn=True)
    rep.result(s, "payment_method sesuai nilai baku", bad_pay == 0, f"{bad_pay} baris", warn=True)
    prep = o["prep_time_min"].dropna()
    bad_prep = int(((prep <= 0) | (prep > 90)).sum())
    rep.result(s, "prep_time_min di rentang 0 sampai 90 menit", bad_prep == 0, f"{bad_prep} baris", warn=True)
    bad_text = int((f["review_text"].dropna() != f["review_text"].dropna().str.strip()).sum())
    rep.result(s, "review_text tanpa spasi berlebih", bad_text == 0, f"{bad_text} baris", warn=True)
    rating = f["rating"].dropna()
    rep.result(s, "rating bernilai 1 sampai 5", rating.between(1, 5).all())


def check_amounts(rep, d):
    s = "4. Nominal, harga, biaya bahan, dan margin"
    items, o, m = d["order_items"], d["orders"], d["menu_cost"]
    items = items.assign(line=items["qty"] * items["unit_price"])
    per_order = items.groupby("order_id")["line"].sum()
    diff = o.set_index("order_id")["total_amount"] - per_order
    rep.result(s, "total_amount = jumlah qty x harga satuan item", int((diff != 0).sum()) == 0,
               f"selisih pada {int((diff != 0).sum())} transaksi")
    merged = items.merge(m[["menu_id", "selling_price"]], on="menu_id")
    rep.result(s, "unit_price = selling_price menu", int((merged["unit_price"] != merged["selling_price"]).sum()) == 0)
    rep.result(s, "qty selalu bilangan bulat positif", bool((items["qty"] >= 1).all()))

    cost = d["recipes"].merge(d["ingredients"][["item_id", "unit_cost"]], on="item_id")
    cost["c"] = cost["qty_per_portion"] * cost["unit_cost"]
    recipe_cost = cost.groupby("menu_id")["c"].sum()
    gap = (m.set_index("menu_id")["food_cost"] - recipe_cost).abs()
    rep.result(s, "food_cost sesuai resep x harga bahan (toleransi Rp25)", bool((gap <= 25).all()),
               f"selisih terbesar Rp{gap.max():.0f}")
    rep.result(s, "food_cost < selling_price", bool((m["food_cost"] < m["selling_price"]).all()))
    rep.result(s, "setiap menu punya resep", bool(m["menu_id"].isin(d["recipes"]["menu_id"]).all()))
    mg = metrics.add_margin(m)
    low = mg[mg["low_margin"]]
    rep.result(s, "ada menu bermargin < 25%", len(low) >= 1, f"{len(low)} menu: " + ", ".join(low["menu_name"]))
    rep.ok(s, "rentang margin menu", f"{mg['margin'].min():.1%} sampai {mg['margin'].max():.1%}")


def check_time(rep, d):
    s = "5. Rentang tanggal, jam operasional, dan meja"
    o = d["orders"].copy()
    o["ts"] = pd.to_datetime(o["order_datetime"], errors="coerce")
    days = o["ts"].dt.date
    expected = cfg.START_DATE.toordinal()
    span = days.max().toordinal() - days.min().toordinal() + 1
    rep.result(s, "periode 30 hari", span == cfg.N_DAYS and days.min() == cfg.START_DATE,
               f"{days.min()} sampai {days.max()} ({span} hari)")
    gap = [b for b, g in o.groupby("branch_id") if g["ts"].dt.date.nunique() != cfg.N_DAYS]
    rep.result(s, "setiap cabang punya transaksi tiap hari", not gap, f"cabang bermasalah: {gap}")
    minutes = o["ts"].dt.hour * 60 + o["ts"].dt.minute
    rep.result(s, "waktu pesan dalam jam operasional (10.00 sampai 21.45, termasuk yang menunggu meja)", bool(minutes.between(600, 1305).all()))

    dine = o[o["service_type"].str.strip().str.lower().eq("dine-in")].copy()
    dur = pd.to_numeric(dine["dine_duration_min"], errors="coerce").dropna()
    rep.result(s, "durasi meja antara 20 dan 180 menit", bool(dur.between(20, 180).all()),
               f"min {dur.min():.0f}, rata-rata {dur.mean():.1f}, maks {dur.max():.0f}")
    t = d["tables"].set_index("table_id")["branch_id"]
    same_branch = dine["table_id"].map(t) == dine["branch_id"]
    rep.result(s, "meja milik cabang yang sama dengan pesanan", bool(same_branch.all()))
    dine = dine.dropna(subset=["dine_duration_min"])
    dine["end"] = dine["ts"] + pd.to_timedelta(pd.to_numeric(dine["dine_duration_min"]), unit="m")
    dine = dine.sort_values(["table_id", "ts"])
    overlap = (dine["ts"] < dine.groupby("table_id")["end"].shift()).sum()
    rep.result(s, "tidak ada dua pesanan memakai meja yang sama pada waktu bersamaan", int(overlap) == 0,
               f"tumpang tindih {int(overlap)}")
    limit = dine["ts"].dt.normalize() + pd.Timedelta(hours=23)
    rep.result(s, "meja selesai dipakai paling lambat 23.00", bool((dine["end"] <= limit).all()))


def check_inventory(rep, d):
    s = "6. Stok bahan dan bahan terbuang"
    led, inv = d["inventory_ledger"], d["inventory"]
    led = led.sort_values(["inventory_id", "date"])
    calc = led["opening_stock"] + led["purchase_qty"] - led["used_qty"] - led["waste_qty"]
    rep.result(s, "stok awal + beli - pakai - buang = stok akhir (tiap hari)", bool((calc - led["closing_stock"]).abs().max() < 0.002),
               f"selisih maks {(calc - led['closing_stock']).abs().max():.4f}")
    nxt = led.groupby("inventory_id")["closing_stock"].shift()
    cont = (led["opening_stock"] - nxt).abs().dropna()
    rep.result(s, "stok awal hari ini = stok akhir kemarin", bool((cont < 0.002).all()))
    rep.result(s, "stok tidak pernah negatif", bool((led["closing_stock"] >= -0.0005).all()))
    rep.result(s, "jumlah terbuang tidak negatif", bool((led["waste_qty"] >= 0).all()))
    agg = led.groupby("inventory_id").agg(used=("used_qty", "sum"), waste=("waste_qty", "sum"),
                                          last=("closing_stock", "last")).join(inv.set_index("inventory_id"))
    rep.result(s, "inventory.used_qty = jumlah used_qty riwayat", bool((agg["used"] - agg["used_qty"]).abs().max() < 0.01))
    rep.result(s, "inventory.waste_qty = jumlah waste_qty riwayat", bool((agg["waste"] - agg["waste_qty"]).abs().max() < 0.01))
    rep.result(s, "inventory.stock_qty = stok akhir hari terakhir", bool((agg["last"] - agg["stock_qty"]).abs().max() < 0.002))

    items, o = d["order_items"], d["orders"]
    base = o[["order_id", "branch_id"]].merge(items, on="order_id").merge(d["recipes"], on="menu_id")
    base["need"] = base["qty"] * base["qty_per_portion"]
    need = base.groupby(["branch_id", "item_id"])["need"].sum()
    got = inv.set_index(["branch_id", "item_id"])["used_qty"]
    cmp = pd.concat([need, got], axis=1).fillna(0)
    rep.result(s, "pemakaian bahan = penjualan item x resep", bool((cmp["need"] - cmp["used_qty"]).abs().max() < 0.05),
               f"selisih maks {(cmp['need'] - cmp['used_qty']).abs().max():.4f}")
    ing = d["ingredients"].set_index("item_id")
    same = (inv["item_name"].values == ing.loc[inv["item_id"], "item_name"].values).all() and \
           (inv["unit"].values == ing.loc[inv["item_id"], "unit"].values).all()
    rep.result(s, "nama dan satuan di inventory sama dengan tabel ingredients", bool(same))
    crit = inv[inv["stock_qty"] <= inv["min_stock"]]
    rep.ok(s, "bahan di bawah atau sama dengan stok minimum", f"{len(crit)} dari {len(inv)} baris inventory")
    values = metrics.inventory_value(inv, d["ingredients"])
    rep.ok(s, "food waste (rata-rata tertimbang nilai)",
           f"{values['waste_value'].sum() / values['used_value'].sum():.2%}; {int((values['waste_pct'] > 0.05).sum())} baris > 5%")


def check_kpi(rep, d, orders_clean=None):
    s = "7. Konsistensi KPI"
    o = d["orders"].copy()
    o["order_datetime"] = pd.to_datetime(o["order_datetime"], errors="coerce")
    o["service_type"] = o["service_type"].str.strip().str.lower()
    items = d["order_items"]
    rev_items = (items["qty"] * items["unit_price"]).sum()
    rep.result(s, "Total Revenue dari orders = dari order_items", int(o["total_amount"].sum()) == int(rev_items),
               f"Rp{o['total_amount'].sum():,}")
    rep.result(s, "Total Orders = order unik pada order_items", o["order_id"].nunique() == items["order_id"].nunique(),
               f"{o['order_id'].nunique():,}")
    kpi = metrics.kpi_summary(o, items, d["menu_cost"], d["tables"], d["inventory"], d["ingredients"], d["feedback"])
    for name, val in kpi.items():
        rep.ok(s, name, f"{val:,}")
    occ = metrics.occupancy_hourly(o, d["tables"])
    rep.result(s, "okupansi tiap jam berada di rentang 0 sampai 100%", bool(occ["occupancy"].between(0, 1.0001).all()),
               f"maks {occ['occupancy'].max():.1%}")
    n_late = int((o["prep_time_min"] > cfg.LATE_LIMIT_MIN).sum())
    rep.ok(s, f"jumlah pesanan terlambat (> {cfg.LATE_LIMIT_MIN} menit)", f"{n_late:,} dari {o['prep_time_min'].notna().sum():,} berwaktu valid")
    rep.result(s, "maksimal satu ulasan per transaksi", not d["feedback"]["order_id"].duplicated().any())
    return kpi


def check_reproducible(rep, raw_dir):
    s = "8. Reproduksibilitas"
    from .generate_dataset import build_all, save_all
    with tempfile.TemporaryDirectory() as tmp:
        data, log, _ = build_all(cfg.SEED, dirty=(Path(raw_dir) / "dirty_injection_log.csv").exists())
        save_all(data, log, Path(tmp))
        diffs = [n for n in TABLES if (Path(tmp) / f"{n}.csv").read_bytes() != (Path(raw_dir) / f"{n}.csv").read_bytes()]
    rep.result(s, f"generator dengan seed {cfg.SEED} menghasilkan CSV identik", not diffs, f"berbeda: {diffs}" if diffs else "")


def main():
    parser = argparse.ArgumentParser(description="Validasi dataset SARANAH")
    parser.add_argument("--dir", default=str(cfg.RAW_DIR))
    parser.add_argument("--strict", action="store_true", help="anggap temuan kualitas data sebagai kegagalan")
    parser.add_argument("--repro", action="store_true", help="cek hasil generator identik (hanya untuk data/raw)")
    parser.add_argument("--report", help="simpan laporan ke berkas teks")
    args = parser.parse_args()

    rep = Report(args.strict)
    data = load(args.dir)
    check_counts(rep, data)
    check_keys(rep, data)
    check_quality(rep, data)
    check_amounts(rep, data)
    check_time(rep, data)
    check_inventory(rep, data)
    check_kpi(rep, data)
    if args.repro:
        check_reproducible(rep, args.dir)
    text = f"Validasi dataset: {args.dir}\n" + rep.render()
    print(text)
    if args.report:
        Path(args.report).write_text(text + "\n", encoding="utf-8")
    sys.exit(1 if rep.failed() else 0)


if __name__ == "__main__":
    main()
