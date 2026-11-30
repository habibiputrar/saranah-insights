"""Entry point dashboard SARANAH untuk Streamlit."""
from base64 import b64decode, b64encode
from datetime import timedelta
from functools import partial
from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.graph_objects as go
import streamlit as st

from app.analysis import Filters, alerts, analyze, date_bounds
from app.charts import charts, daily_plot, number, percent, rupiah
from app.data import DataError, load_data
from app.presentation import export_frame, review_terms
from src.config import CLOSE_HOUR, OPEN_HOUR

ASSETS = ROOT / "app" / "assets"
PAGES = {
    "ringkasan": "Ringkasan", "penjualan": "Penjualan", "operasional": "Operasional",
    "inventaris": "Inventaris", "keuangan": "Keuangan", "cabang": "Cabang",
    "ulasan": "Ulasan", "peringatan": "Peringatan",
}
NAV_ICONS = ("dashboard", "bar_chart", "schedule", "inventory_2", "account_balance_wallet",
             "location_on", "chat_bubble", "notifications")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")
PIN_POSITIONS = ((19, 51), (48, 19), (82, 63))


def local_date(value):
    return f"{value.day} {MONTHS[value.month - 1]} {value.year}"


def navigate(page):
    st.session_state.page = page


def filters_panel(data):
    first, last = date_bounds(data)
    defaults = {"start": first, "end": last, "branch": "", "category": ""}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)

    with st.container(key="filter_bar"):
        period, branch, category, reset = st.columns([2, 1.35, 1.45, 1], vertical_alignment="bottom")
        with period:
            st.caption("Periode")
            active = f"{local_date(st.session_state.start)[:-5]} – {local_date(st.session_state.end)}"
            with st.popover(active, width="stretch"):
                start, end = st.columns(2)
                start.date_input("Tanggal mulai", min_value=first, max_value=last, key="start", format="DD/MM/YYYY")
                end.date_input("Tanggal akhir", min_value=first, max_value=last, key="end", format="DD/MM/YYYY")
                st.caption(f"Data tersedia {local_date(first)} – {local_date(last)}")
                week = {"start": max(first, last - timedelta(days=6)), "end": last}
                st.button("7 hari terakhir", on_click=st.session_state.update, args=(week,))
        cities = data["branches"].set_index("branch_id").city.to_dict()
        branch.selectbox("Cabang", ["", *cities], format_func=lambda key: cities.get(key, "Semua cabang"), key="branch")
        category.selectbox("Kategori menu", ["", *sorted(data["menu_cost"].category.unique())],
                           format_func=lambda label: label or "Semua kategori", key="category")
        reset.button("Reset filter", icon=":material/restart_alt:",
                     on_click=st.session_state.update, args=(defaults,), width="stretch")
    selected = Filters(*(st.session_state[key] for key in defaults))
    if selected.end < selected.start:
        st.error("Tanggal akhir harus sama atau setelah tanggal mulai.")
        st.stop()
    return selected


def sidebar():
    page = st.session_state.setdefault("page", "ringkasan")
    with st.sidebar, st.container(key="sidebar_shell"):
        with st.container(key="brand_logo", horizontal_alignment="center"):
            # Size the logo with CSS so Streamlit keeps a high-resolution PNG.
            st.image((ASSETS / "logo.png").read_bytes(), width="content", output_format="PNG")
        with st.container(key="sidebar_menu", gap="xxsmall"):
            st.html('<div class="sidebar-section-label">DASHBOARD</div>')
            for (key, label), icon in zip(PAGES.items(), NAV_ICONS):
                st.button(label, key=f"nav_{key}", icon=f":material/{icon}:", width="stretch",
                          type="primary" if key == page else "secondary", on_click=navigate, args=(key,))
        name, role = st.session_state.setdefault("profile", ("Pengguna", "Manajer restoran"))
        with st.container(key="sidebar_profile"):
            identity = st.empty()
            with st.popover("Edit profil", icon=":material/edit:"):
                with st.form("profile_editor"):
                    name = st.text_input("Nama", value=name, max_chars=40)
                    role = st.text_input("Peran", value=role, max_chars=50)
                    if st.form_submit_button("Simpan", key="profile_save", type="primary"):
                        if name.strip() and role.strip():
                            st.session_state.profile = (name.strip(), role.strip())
                        else:
                            st.error("Isi nama dan peran.")
            name, role = st.session_state.profile
            identity.html(f'<div class="profile-ident"><span aria-hidden="true">{escape(name[0].upper())}</span>'
                          f'<div><strong>{escape(name)}</strong><small>{escape(role)}</small></div></div>')
    return page


def download(page, result, branch, notices, detail="", label="Unduh CSV"):
    frame = export_frame(page, result, branch, notices, detail)
    filename = f"saranah-{detail or page}.csv"
    st.download_button(label, frame.to_csv(index=False).encode("utf-8-sig"), filename, "text/csv",
                       key=filename, on_click="ignore", icon=":material/download:",
                       type="secondary" if detail else "primary")


KPI_DETAILS = {
    "Pendapatan": "Total penjualan",
    "Jumlah pesanan": "Pesanan unik",
    "Waktu persiapan": "Rata-rata hingga siap saji",
    "Rata-rata pesanan": "Per pesanan unik",
    "Pesanan terlambat": "Persiapan lebih dari 20 menit",
    "Persentase terlambat": "Dari pesanan dalam cakupan",
    "Stok menipis": "Pada atau di bawah batas minimum",
    "Persediaan tercatat": "Pasangan bahan dan cabang",
    "Tanggal stok": "Posisi stok pada akhir hari",
    "Biaya bahan": "Berdasarkan porsi terjual",
    "Margin setelah bahan": "Sebelum biaya operasional",
    "Rating rata-rata": "Penilaian pelanggan",
    "Jumlah ulasan": "Pada periode terpilih",
    "Cakupan ulasan": "Pesanan dengan ulasan",
}


def cards(*metrics, summary=False):
    css_key = "indicator_cards" if summary else "kpi_cards"
    with st.container(key=css_key):
        widths = [1.4, 1, 1, 1] if len(metrics) == 4 and not summary else len(metrics)
        columns = st.columns(widths, gap="medium")
        for index, (column, (label, value)) in enumerate(zip(columns, metrics)):
            with column, st.container(key=f"{css_key}_{index}"):
                st.metric(label, value, border=not summary, width="stretch")
                if not summary:
                    st.caption(KPI_DETAILS[label])


def panel_heading(title, hint=None):
    description = f'<p class="panel-description">{escape(hint)}</p>' if hint else ""
    st.html(f'<div class="panel-heading"><h2 class="panel-title">{escape(title)}</h2>{description}</div>')


def table(title, fields, rows, hint=None, *, numeric=(), action=None):
    with st.container(border=True, key=f"table_{title}"):
        with st.container(key=f"panel_heading_{title}"):
            if action:
                heading, controls = st.columns([5, 2], vertical_alignment="top")
                with heading:
                    panel_heading(title, hint)
                with controls:
                    action()
            else:
                panel_heading(title, hint)
        if not rows:
            st.info("Tidak ada data untuk filter ini.")
            return
        head = "".join(f'<th scope="col" class="{"numeric" if i in numeric else ""}">{escape(field)}</th>'
                       for i, field in enumerate(fields))
        body = "".join(
            "<tr>" + "".join(f'<td class="{"numeric" if i in numeric else ""}">{escape(str(value))}</td>'
                              for i, value in enumerate(row)) + "</tr>"
            for row in rows
        )
        st.html(f'<div class="dashboard-table-scroll" tabindex="0" role="region" aria-label="{escape(title)}">'
                f'<table class="dashboard-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def show_charts(page, result, terms=None):
    for i, (title, content) in enumerate(charts(page, result, terms)):
        with st.container(border=True, key=f"chart_{page}_{i}"):
            panel_heading(title)
            st.image(b64decode(content), width="stretch")


def prep_minutes(value):
    return "—" if value is None else f"{number(value, 2)} menit"


def select_pin(map_key, visible):
    points = st.session_state[map_key].selection.points
    if points and points[-1]["customdata"] in visible:
        st.session_state.pin = points[-1]["customdata"]


def branch_map(data, result, filters):
    branches = list(data["branches"].itertuples(index=False))
    pins = [(b, xy) for b, xy in zip(branches, PIN_POSITIONS)
            if not filters.branch or b.branch_id == filters.branch]
    cities = {b.branch_id: b.city for b, _ in pins}
    if st.session_state.get("pin") not in cities:
        st.session_state.pin = next(iter(cities))
    with st.container(border=True, key="branch_panel"):
        st.subheader("Lokasi cabang")
        if len(cities) > 1:
            selected = st.pills("Pilih cabang", list(cities), format_func=cities.get,
                                key="pin", required=True, label_visibility="collapsed")
        else:
            selected = st.session_state.pin
        return render_branch_map(data, result, filters, pins, cities, selected)


def render_branch_map(data, result, filters, pins, cities, selected):
    """Render the map and selected branch together inside one visual panel."""
    branch = next(b for b, _ in pins if b.branch_id == selected)

    fig = go.Figure(go.Scatter(
        x=[xy[0] for _, xy in pins], y=[xy[1] for _, xy in pins], text=list(cities.values()),
        customdata=list(cities), mode="markers+text", textposition="bottom center",
        marker=dict(size=[28 if key == selected else 22 for key in cities],
                    color=["#216747" if key == selected else "#55775e" for key in cities],
                    line=dict(color=["#b68a32" if key == selected else "white" for key in cities], width=3)),
        selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
        hovertemplate="%{text}<extra></extra>"))
    background = b64encode((ASSETS / "map.svg").read_bytes()).decode("ascii")
    fig.add_layout_image(source="data:image/svg+xml;base64," + background, xref="paper", yref="paper",
                         x=0, y=1, sizex=1, sizey=1, sizing="stretch", layer="below")
    fig.update_xaxes(range=[0, 100], visible=False, fixedrange=True)
    fig.update_yaxes(range=[100, 0], visible=False, fixedrange=True)
    fig.update_layout(height=380, margin=dict(l=12, r=12, b=12, t=12),
                      font=dict(family="Arial", size=14, color="#20382d"),
                      clickmode="event+select", dragmode=False, paper_bgcolor="#eef2e8")

    map_column, info = st.columns([3, 2], gap="large")
    map_key = "branch_map_" + (filters.branch or "all")
    map_column.plotly_chart(fig, key=map_key, on_select=lambda: select_pin(map_key, cities),
                            selection_mode="points", config={"displayModeBar": False}, theme=None)
    map_column.caption("Peta ilustrasi")
    sales = result["branch_sales"][["revenue", "orders"]].reindex([selected], fill_value=0).iloc[0]
    table_count = data["tables"].branch_id.eq(selected).sum()
    with info, st.container(key="branch_detail"):
        st.subheader(branch.branch_name)
        st.markdown(escape(branch.address))
        st.caption(f"Jam buka {OPEN_HOUR:02}.00–{CLOSE_HOUR:02}.00 · {number(table_count)} meja")
        with st.container(key="branch_metrics"):
            st.metric("Pendapatan", rupiah(sales.revenue), border=True)
            st.metric("Pesanan", number(sales.orders), border=True)
    return selected


def render_page(page, result, filters, notices):
    revenue, count = rupiah(result["revenue"]), number(result["count"])
    late, critical = len(result["late"]), len(result["critical"])
    if not result["count"] and page not in ("inventaris", "peringatan"):
        st.info("Tidak ada pesanan untuk filter ini.")

    if page == "ringkasan":
        cards(("Pendapatan", revenue), ("Jumlah pesanan", count),
              ("Waktu persiapan", prep_minutes(result["prep"])),
              ("Pesanan terlambat", percent(result["delay_share"])))
        with st.container(key="overview_panels"):
            graphs, status = st.columns([1.46, 1])
            with graphs:
                show_charts(page, result)
            with status, st.container(border=True, key="restaurant_status"):
                st.subheader("Status restoran")
                status_rows = [
                    ("Pesanan terlambat", f"{number(late)} pesanan · {percent(result['delay_share'])}",
                     "Lihat pesanan", "operasional"),
                    ("Stok menipis", f"{number(critical)} bahan–cabang", "Lihat stok", "inventaris"),
                    ("Peringatan otomatis", f"{number(len(notices))} peringatan", "Buka peringatan", "peringatan"),
                ]
                for label, value, action, target in status_rows:
                    with st.container(key=f"status_{target}"):
                        st.markdown(f"**{label}**")
                        detail, link = st.columns([1.2, 1], vertical_alignment="center")
                        detail.caption(value)
                        link.button(action, on_click=navigate, args=(target,))
        with st.container(border=True, key="overview_indicators"):
            st.subheader("Indikator lainnya")
            cards(("Pesanan terlambat", percent(result["delay_share"])),
                  ("Okupansi meja", percent(result["occupancy_share"])),
                  ("Margin setelah bahan", percent(result["margin"])),
                  ("Bahan terbuang", percent(result["waste_share"])), summary=True)
            if filters.category:
                st.caption("Okupansi dan bahan terbuang mencakup semua kategori.")

    elif page == "penjualan":
        cards(("Pendapatan", revenue), ("Jumlah pesanan", count), ("Rata-rata pesanan", rupiah(result["aov"])))
        table("Menu terlaris", ["Peringkat", "Menu", "Kategori", "Terjual (porsi)", "Pendapatan"],
              [(m.rank, m.menu_name, m.category, number(m.qty), rupiah(m.revenue)) for m in result["sales"].itertuples()],
              "Diurutkan dari jumlah porsi terbanyak.")
        if result["count"]:
            with st.container(border=True, key="chart_daily"):
                panel_heading("Tren pendapatan harian")
                st.plotly_chart(daily_plot(result["daily"]), theme=None)
            show_charts(page, result)

    elif page == "operasional":
        cards(("Waktu persiapan", prep_minutes(result["prep"])), ("Pesanan terlambat", number(late)),
              ("Persentase terlambat", percent(result["delay_share"])))
        table("Pesanan terlambat", ["ID pesanan", "Tanggal", "Cabang", "Persiapan (menit)", "Lewat batas (menit)"],
              [(o.order_id, local_date(o.order_datetime), o.city, number(o.prep_time_min, 1), number(o.over_limit, 1))
               for o in result["late"].itertuples()], "Persiapan di atas 20 menit. Diurutkan dari waktu terlama.")
        if late:
            download(page, result, None, notices, "terlambat", "Unduh pesanan terlambat")
        show_charts(page, result)
        table("Jam dengan okupansi di atas 85%", ["Tanggal", "Jam", "Cabang", "Okupansi"],
              [(o.date.strftime("%d/%m/%Y"), f"{o.hour:02}.00", o.city, percent(o.occupancy))
               for o in result["high_occupancy"].itertuples()], "Mencakup seluruh meja dan kategori.")
        if len(result["high_occupancy"]):
            download(page, result, None, notices, "okupansi", "Unduh okupansi tinggi")
        st.subheader("Alur layanan pesanan")
        st.html("""
            <ol style="display:flex;flex-wrap:wrap;gap:1rem;padding:0;list-style-position:inside">
              <li>Catat pesanan</li><li>Siapkan menu</li>
              <li>Sajikan atau serahkan</li><li>Selesaikan pesanan</li>
            </ol>
        """)

    elif page == "inventaris":
        cards(("Stok menipis", number(critical)), ("Persediaan tercatat", number(len(result["stock"]))),
              ("Tanggal stok", local_date(filters.end)))
        table("Bahan yang stoknya menipis", ["Bahan", "Cabang", "Stok akhir hari", "Minimum", "Kekurangan"],
              [(s.item_name, s.city, f"{number(s.stock_qty, 3)} {s.unit}", f"{number(s.min_stock, 3)} {s.unit}",
                f"{number(s.shortage, 3)} {s.unit}") for s in result["critical"].itertuples()],
              "Diurutkan dari stok terendah relatif terhadap batas minimum.")
        table("Bahan terbuang di atas 5%", ["Bahan", "Cabang", "Pemakaian", "Terbuang", "Rasio"],
              [(s.item_name, s.city, f"{number(s.used_qty, 3)} {s.unit}", f"{number(s.waste_qty, 3)} {s.unit}",
                percent(s.fraction)) for s in result["high_waste"].itertuples()],
              "Dihitung dari mutasi bahan selama periode aktif untuk semua kategori.")
        if len(result["high_waste"]):
            download(page, result, None, notices, "limbah", "Unduh bahan terbuang")

    elif page == "keuangan":
        cards(("Pendapatan", revenue), ("Biaya bahan", rupiah(result["cost"])),
              ("Margin setelah bahan", percent(result["margin"])))
        margin_export = (partial(download, page, result, None, notices, "margin", "Unduh margin rendah")
                         if len(result["low_margin"]) else None)
        table("Menu dengan margin di bawah 25%", ["Menu", "Harga jual", "Biaya bahan", "Margin"],
              [(m.menu_name, rupiah(m.selling_price), rupiah(m.food_cost), percent(m.margin))
               for m in result["low_margin"].itertuples()], "Menu yang terjual dalam cakupan filter.",
              numeric=(1, 2, 3), action=margin_export)
        show_charts(page, result)

    elif page == "ulasan":
        rating = "—" if result["rating"] is None else f"{number(result['rating'], 2)} / 5"
        cards(("Rating rata-rata", rating), ("Jumlah ulasan", number(len(result["reviews"]))),
              ("Cakupan ulasan", percent(result["coverage"])))
        terms = review_terms(result["reviews"])
        show_charts(page, result, terms)
        reviews = result["reviews"].sort_values(["rating", "order_datetime"], ascending=[True, False])
        table("Ulasan pelanggan", ["Tanggal", "Cabang", "Rating (1–5)", "Ulasan"],
              [(local_date(r.order_datetime), r.city, r.rating, r.review_text) for r in reviews.itertuples()],
              "Rating terendah ditampilkan lebih dulu.")

    elif page == "peringatan":
        if not notices:
            st.info("Tidak ada peringatan untuk filter ini.")
        actions = {"terlambat": "Lihat pesanan", "stok": "Lihat stok", "margin": "Lihat margin",
                   "limbah": "Lihat bahan terbuang", "okupansi": "Lihat okupansi", "ulasan": "Lihat ulasan"}
        for title, count, unit, rule, action, target, anchor in notices:
            with st.container(border=True, key=f"alert_panel_{anchor}"):
                heading, impact = st.columns([4, 1], vertical_alignment="center")
                heading.subheader(title)
                impact.html(f'<span class="alert-impact">{number(count)} {escape(unit)}</span>')
                with st.container(gap="xxsmall"):
                    st.caption("Status")
                    st.write(rule)
                with st.container(gap="xxsmall"):
                    st.caption("Tindakan")
                    st.write(action)
                with st.container(horizontal_alignment="right"):
                    st.button(actions[anchor], key=anchor, on_click=navigate, args=(target,))


def main():
    st.set_page_config(page_title="Dashboard Saranah", page_icon=str(ASSETS / "logo.png"),
                       layout="wide", initial_sidebar_state="expanded")
    st.html(ASSETS / "dashboard.css")
    page = sidebar()
    with st.container(key="sidebar_behavior"):
        script = (ASSETS / "sidebar.js").read_text(encoding="utf-8")
        st.html(f"<script>{script}</script>", unsafe_allow_javascript=True)
    st.html(f'<div class="dashboard-trail"><span>Dashboard / {PAGES[page]}</span></div>'
            f'<div class="mobile-nav-title">{PAGES[page]}</div>')
    with st.container(key="title_row"):
        heading, actions = st.columns([4, 1.3], vertical_alignment="center")
        heading.title("Dashboard Saranah" if page == "ringkasan" else PAGES[page])
        download_slot = actions.empty()
    try:
        data = load_data()
    except DataError as error:
        st.error(str(error))
        st.stop()
    filters = filters_panel(data)
    result = analyze(data, filters)
    notices = alerts(result, filters)
    with st.container(key="page_content"):
        branch = None
        if page == "cabang":
            branch = branch_map(data, result, filters)
        else:
            render_page(page, result, filters, notices)
    with download_slot:
        download(page, result, branch, notices)


if __name__ == "__main__":
    main()
