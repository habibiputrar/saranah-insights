import csv
from collections import Counter
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from app.analysis import Filters, analyze
from app.data import DataError, load_data
from streamlit.testing.v1 import AppTest

from app.main import PAGES
from app.presentation import export_frame

PERIOD = Filters(date(2026, 10, 5), date(2026, 11, 3))
COMBINED = Filters(date(2026, 10, 8), date(2026, 10, 11), "BR-02", "Minuman")
DATA = Path(__file__).resolve().parents[1] / "data" / "clean"


def read_csv(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class DashboardTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()
        cls.full = analyze(cls.data, PERIOD)

    def test_full_results_against_csv(self):
        orders = read_csv("orders")
        items = read_csv("order_items")
        menus = {row["menu_id"]: row for row in read_csv("menu_cost")}
        result = self.full
        revenue = sum(int(row["total_amount"]) for row in orders)
        self.assertEqual(result["revenue"], revenue)
        self.assertEqual(result["daily"].sum(), revenue)
        self.assertEqual(result["count"], len(orders))
        self.assertEqual(len(result["late"]), sum(float(o["prep_time_min"]) > 20 for o in orders))
        self.assertEqual(result["late"].iat[0, 0], max(orders, key=lambda o: float(o["prep_time_min"]))["order_id"])
        rank = Counter()
        cost = 0
        for row in items:
            rank[row["menu_id"]] += int(row["qty"])
            cost += int(row["qty"]) * int(menus[row["menu_id"]]["food_cost"])
        top, qty = rank.most_common(1)[0]
        self.assertEqual((result["sales"].iloc[0].menu_id, result["sales"].iloc[0].qty), (top, qty))
        self.assertEqual(result["cost"], cost)
        self.assertAlmostEqual(result["margin"], 1 - cost / revenue)
        self.assertAlmostEqual(result["occupancy_share"], .1855, places=4)
        feedback = read_csv("feedback")
        self.assertAlmostEqual(result["rating"], sum(int(row["rating"]) for row in feedback) / len(feedback))
        self.assertAlmostEqual(result["coverage"], len(feedback) / len(orders))

    def test_filters_and_reset(self):
        scopes = [
            (Filters(COMBINED.start, COMBINED.end), self.full["count"], "date"),
            (Filters(PERIOD.start, PERIOD.end, "BR-02"), 2267, "branch"),
            (Filters(PERIOD.start, PERIOD.end, category="Nasi"), 106722000, "category"),
        ]
        for scope, expected, field in scopes:
            with self.subTest(field=field):
                result = analyze(self.data, scope)
                if field == "date":
                    self.assertLess(result["count"], expected)
                    self.assertTrue(result["orders"].order_datetime.dt.date.between(scope.start, scope.end).all())
                elif field == "branch":
                    self.assertEqual(result["count"], expected)
                else:
                    self.assertEqual(set(result["lines"].category), {"Nasi"})
                    self.assertEqual(result["revenue"], expected)
        combined = analyze(self.data, COMBINED)
        self.assertEqual((combined["revenue"], combined["count"], combined["cost"], len(combined["late"])),
                         (9465000, 304, 3631100, 88))
        ui = self.open_dashboard()
        ui.date_input(key="start").set_value(COMBINED.start)
        ui.date_input(key="end").set_value(COMBINED.end)
        ui.selectbox(key="branch").set_value("BR-02")
        ui.selectbox(key="category").set_value("Minuman")
        ui.run()
        self.assertEqual(ui.metric[0].value, "Rp9.465.000")
        self.assertEqual(ui.metric[1].value, "304")
        next(b for b in ui.button if b.label == "Reset filter").click().run()
        self.assertEqual(ui.metric[0].value, "Rp1.269.330.000")
        self.assertEqual(ui.date_input(key="start").value, PERIOD.start)
        self.assertEqual(ui.selectbox(key="branch").value, "")
        self.assertEqual(ui.selectbox(key="category").value, "")

    def test_inventory_uses_end_date(self):
        latest = read_csv("inventory")
        self.assertEqual(len(self.full["critical"]), sum(float(x["stock_qty"]) <= float(x["min_stock"]) for x in latest))
        scoped = analyze(self.data, COMBINED)
        closing = {(row["date"], row["inventory_id"]): float(row["closing_stock"]) for row in read_csv("inventory_ledger")}
        expected_ids = {row["item_id"] for row in read_csv("recipes")
                        if row["menu_id"] in {m["menu_id"] for m in read_csv("menu_cost") if m["category"] == "Minuman"}}
        self.assertEqual(set(scoped["stock"].item_id), expected_ids)
        for record in scoped["stock"].itertuples():
            self.assertEqual(record.branch_id, "BR-02")
            self.assertEqual(record.stock_qty, closing[("2026-10-11", record.inventory_id)])
            self.assertAlmostEqual(record.shortage, max(record.min_stock - record.stock_qty, 0), places=3)

    def open_dashboard(self):
        ui = AppTest.from_file(str(DATA.parents[1] / "app" / "main.py"), default_timeout=30).run()
        self.assertFalse(ui.exception)
        return ui

    def test_invalid_and_empty_results(self):
        ui = self.open_dashboard()
        ui.date_input(key="start").set_value(COMBINED.end)
        ui.date_input(key="end").set_value(COMBINED.start)
        ui.run()
        self.assertIn("Tanggal akhir", ui.error[0].value)
        self.assertFalse(ui.exception)
        no_sales = {**self.data, "lines": self.data["lines"].iloc[:0]}
        with patch("app.data.load_data", return_value=no_sales):
            ui = self.open_dashboard()
        self.assertIn("Tidak ada pesanan", ui.info[0].value)
        result = analyze(no_sales, PERIOD)
        for key in ("aov", "margin", "coverage", "delay_share", "prep"):
            self.assertIsNone(result[key])
        with TemporaryDirectory() as missing:
            with self.assertRaisesRegex(DataError, "branches.csv"):
                load_data(Path(missing))

    def test_pages_navigation_pin_and_profile(self):
        ui = self.open_dashboard()
        for page, heading in PAGES.items():
            with self.subTest(page=page):
                ui.button(key=f"nav_{page}").click().run()
                self.assertFalse(ui.exception)
                self.assertEqual(ui.title[0].value, "Dashboard Saranah" if page == "ringkasan" else heading)
                self.assertTrue(ui.get("download_button"))
                if page == "penjualan":
                    menu_heading = next(item.proto.body for item in ui.get("html") if "Menu terlaris</h2>" in item.proto.body)
                    self.assertIn('class="panel-description">Diurutkan dari jumlah porsi terbanyak.', menu_heading)
        headings = [h.value for h in ui.subheader]
        self.assertIn("Pesanan terlambat", headings)
        self.assertIn("Stok menipis", headings)
        ui.button(key="stok").click().run()
        self.assertEqual(ui.title[0].value, "Inventaris")
        ui.button(key="nav_cabang").click().run()
        ui.button_group(key="pin").set_value("BR-03").run()
        self.assertIn("SARANAH Payakumbuh", [h.value for h in ui.subheader])
        self.assertEqual(ui.metric[0].value, "Rp239.388.000")
        ui.selectbox(key="branch").set_value("BR-01").run()
        self.assertIn("SARANAH Padang", [h.value for h in ui.subheader])
        self.assertNotIn("Peta dan alamat merupakan ilustrasi lokasi.", [c.value for c in ui.caption])
        ui.text_input[0].set_value("Penguji")
        ui.text_input[1].set_value("Dapur")
        next(b for b in ui.button if b.label == "Simpan").click().run()
        ui.button(key="nav_ringkasan").click().run()
        profile = next(item.proto.body for item in ui.sidebar.get("html") if "profile-ident" in item.proto.body)
        self.assertIn("Penguji", profile)
        self.assertIn("Dapur", profile)

    def test_download_matches_filters(self):
        combined = analyze(self.data, COMBINED)
        records = export_frame("ringkasan", combined, None, [], "")
        self.assertEqual(set(records.category), {"Minuman"})
        self.assertEqual(set(records.branch_id), {"BR-02"})
        self.assertEqual(records.order_id.nunique(), 304)
        self.assertEqual(records.revenue.sum(), 9465000)
        late = export_frame("operasional", combined, None, [], "terlambat")
        self.assertEqual(len(late), 88)
        branch = export_frame("cabang", self.full, "BR-03", [], "")
        self.assertEqual(branch.to_dict("records"), [{"branch_id": "BR-03", "revenue": 239388000, "orders": 1638}])
