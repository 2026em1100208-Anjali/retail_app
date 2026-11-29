from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import gc
import os

gc.collect()
# ------------------------------------------------------------
# BITS Retail | Sales & Profitability Dashboard (2024-2026)
# ------------------------------------------------------------

st.set_page_config(
    page_title="BITS Retail | Sales & Profitability",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Theme system: "dark" and "light" palettes, switched from the sidebar.
# ------------------------------------------------------------
THEMES = {
    "dark": dict(
        plotly="plotly_dark",
        bg="radial-gradient(1100px 560px at 8% -8%, #14213d 0%, #0b1220 58%)",
        header="rgba(11,18,32,.85)", text="#dbe4f0", text2="#cbd5e3", muted="#8393ab",
        h1="#f8fafc", h2="#e8eef8", h3="#cbd8ea", rule="#1d2a42",
        card="linear-gradient(160deg, #131f35 0%, #0f1829 100%)", card_flat="#101a2d",
        border="#223250", shadow="rgba(0,0,0,.35)", accent="#22d3b0",
        kpi_label="#8fa1ba", kpi_value="#f1f5fb", insight_text="#d3deec", insight_b="#ffffff",
        side="linear-gradient(180deg, #0f1a2e 0%, #0b1220 100%)", side_border="#1d2a42",
        side_label="#9fb0c8", side_title="#f1f5fb", side_sub="#7f90a9",
        hero="linear-gradient(120deg, #162a50 0%, #10305a 38%, #0d4a5c 100%)", hero_border="#27406b",
        hero_h="#ffffff", hero_p="#b4c6e0", pill_bg="rgba(255,255,255,.08)",
        pill_border="rgba(255,255,255,.14)", pill_text="#d7e4f7",
        badge="linear-gradient(135deg, #22d3b0, #3b82f6)", badge_text="#06111f",
        ttl="#eef3fb", kpi_head="#8fa1ba",
        input_bg="#0f1829", input_border="#263756", input_text="#dbe4f0",
        tag_bg="#1e3a66", tag_text="#dbeafe",
        chip_bg="rgba(34,211,176,.16)", chip_text="#7ef0d6", chip_border="#22d3b0",
        btn_bg="#16243d", btn_text="#dbe4f0", btn_border="#2a3d5f",
        panel="rgba(15,24,41,.72)", table_head="#16243d", table_row="#101a2d", table_alt="#0f1829",
        # chart colours
        blue="#4c8dff", green="#2dd4a7", orange="#fbbf24", red="#f87171",
        years={2024: "#5f7fb3", 2025: "#6aa8ff", 2026: "#22d3ee"},
        scale=["#f87171", "#fbbf24", "#2dd4a7"],
        c_font="#9fb0c8", c_title="#e8eef8", c_tick="#8393ab", c_grid="#1b2842",
        c_line="#26375a", c_zero="#2f4268", c_hover_bg="#0a101c", c_hover_border="#2a3d5f",
        c_hover_font="#f1f5fb", c_legend_bg="rgba(16,26,45,.85)", c_legend_border="#223250",
    ),
    "light": dict(
        plotly="plotly_white",
        bg="linear-gradient(180deg, #f5f8fd 0%, #e9eff8 100%)",
        header="rgba(245,248,253,.9)", text="#1e2b40", text2="#2a3a52", muted="#6a7b93",
        h1="#102341", h2="#14284a", h3="#1f3b63", rule="#d9e2ee",
        card="linear-gradient(160deg, #ffffff 0%, #f6f9fd 100%)", card_flat="#ffffff",
        border="#dbe4f0", shadow="rgba(30,60,110,.10)", accent="#0f9d7a",
        kpi_label="#64748b", kpi_value="#14284a", insight_text="#24364b", insight_b="#0f2a4d",
        side="linear-gradient(180deg, #ffffff 0%, #eef3fa 100%)", side_border="#dbe4f0",
        side_label="#5b6c85", side_title="#14284a", side_sub="#7a8aa1",
        hero="linear-gradient(120deg, #2563eb 0%, #1d6fd8 45%, #0ea5a4 100%)", hero_border="#3b82f6",
        hero_h="#ffffff", hero_p="#e3eeff", pill_bg="rgba(255,255,255,.18)",
        pill_border="rgba(255,255,255,.30)", pill_text="#ffffff",
        badge="linear-gradient(135deg, #0f9d7a, #2563eb)", badge_text="#ffffff",
        ttl="#14284a", kpi_head="#64748b",
        input_bg="#ffffff", input_border="#cfd9e8", input_text="#1e2b40",
        tag_bg="#dbe7fb", tag_text="#1e3a8a",
        chip_bg="#e0f5ef", chip_text="#0b6b55", chip_border="#0f9d7a",
        btn_bg="#ffffff", btn_text="#1e2b40", btn_border="#cfd9e8",
        panel="rgba(255,255,255,.85)", table_head="#eaf0f9", table_row="#ffffff", table_alt="#f6f9fd",
        blue="#2563eb", green="#0f9d7a", orange="#d97706", red="#dc2626",
        years={2024: "#9db4d9", 2025: "#4f78c4", 2026: "#173a8a"},
        scale=["#dc2626", "#f3c969", "#0f9d7a"],
        c_font="#52647a", c_title="#183b63", c_tick="#64748b", c_grid="#edf1f5",
        c_line="#dce4ed", c_zero="#cbd5e1", c_hover_bg="#17365d", c_hover_border="#17365d",
        c_hover_font="#ffffff", c_legend_bg="rgba(255,255,255,.85)", c_legend_border="#e7edf4",
    ),
}

CSS_TEMPLATE = """
<style>
    .stApp {background: @bg@; color: @text@;}
    [data-testid="stHeader"] {background: @header@; backdrop-filter: blur(8px);}
    .block-container {padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1480px;}
    h1 {color:@h1@; letter-spacing:-.7px; font-weight:750;}
    h2 {color:@h2@; letter-spacing:-.35px; padding-top:.25rem;}
    h3 {color:@h3@;}
    p, li, label, .stMarkdown {color:@text2@;}
    [data-testid="stCaptionContainer"], .small-muted {color:@muted@;}
    hr {border-color:@rule@;}

    [data-testid="stMetric"] {
        background:@card@; border:1px solid @border@; border-top:3px solid @accent@;
        border-radius:14px; padding:15px 17px; box-shadow:0 4px 18px @shadow@;
    }
    [data-testid="stMetricLabel"] p {font-size:.82rem;color:@kpi_label@;font-weight:600;}
    [data-testid="stMetricValue"] {font-size:1.55rem;color:@kpi_value@;font-weight:750;}
    [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"], [data-testid="column"]:nth-child(2) [data-testid="stMetric"] {border-top-color:#4c8dff;}
    [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"], [data-testid="column"]:nth-child(3) [data-testid="stMetric"] {border-top-color:#a78bfa;}
    [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"], [data-testid="column"]:nth-child(4) [data-testid="stMetric"] {border-top-color:#fbbf24;}
    [data-testid="stColumn"]:nth-child(5) [data-testid="stMetric"], [data-testid="column"]:nth-child(5) [data-testid="stMetric"] {border-top-color:#f472b6;}
    [data-testid="stColumn"]:nth-child(6) [data-testid="stMetric"], [data-testid="column"]:nth-child(6) [data-testid="stMetric"] {border-top-color:#f87171;}

    .insight-card {
        background:@card@; border:1px solid @border@; border-left:4px solid @accent@;
        border-radius:10px; padding:13px 16px; margin:10px 0 16px 0;
        color:@insight_text@; line-height:1.65; box-shadow:0 4px 16px @shadow@;
    }
    .insight-card b {color:@insight_b@;}

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color:@border@ !important; background:@panel@; border-radius:14px;
    }

    [data-testid="stSidebar"] {background:@side@; border-right:1px solid @side_border@;}
    [data-testid="stSidebar"] label p {color:@side_label@; font-size:.78rem; font-weight:650;
        text-transform:uppercase; letter-spacing:.6px;}
    .side-title {font-size:1.15rem; font-weight:750; color:@side_title@; letter-spacing:-.2px;}
    .side-sub {font-size:.8rem; color:@side_sub@; margin:-2px 0 10px 0;}

    div[data-baseweb="select"] > div {background:@input_bg@; border-radius:9px; border-color:@input_border@; min-height:40px; color:@input_text@;}
    div[data-baseweb="select"] span[data-baseweb="tag"] {
        background:@chip_bg@ !important; color:@chip_text@ !important;
        border:1px solid @chip_border@; border-radius:6px;
    }
    span[data-baseweb="tag"] span {color:@chip_text@ !important;}
    span[data-baseweb="tag"] svg {fill:@chip_text@;}
    div[data-baseweb="select"] input::placeholder {color:@muted@ !important; opacity:1;}
    div[data-baseweb="select"] svg {fill:@input_text@;}
    div[data-baseweb="select"] input, div[data-baseweb="select"] div {color:@input_text@;}
    [data-testid="stDateInput"] input {background:@input_bg@; color:@input_text@;}
    [data-testid="stDateInput"] div[data-baseweb="input"] {background:@input_bg@; border-color:@input_border@; border-radius:9px;}

    .stButton>button, .stDownloadButton>button {
        border-radius:8px; font-weight:600; background:@btn_bg@; color:@btn_text@; border:1px solid @btn_border@;
    }
    .stButton>button:hover, .stDownloadButton>button:hover {
        border-color:@accent@; color:@accent@; background:@btn_bg@;
    }

    .hero {
        background:@hero@; border:1px solid @hero_border@; border-radius:18px; padding:26px 20px;
        margin-top:50px; margin-bottom:18px; box-shadow:0 10px 34px @shadow@; position:relative; overflow:hidden;
    }
    .hero::after {
        content:""; position:absolute; right:-70px; top:-90px; width:300px; height:300px;
        background: radial-gradient(circle, rgba(255,255,255,.22) 0%, rgba(255,255,255,0) 70%);
    }
    .hero h1 {margin:0; font-size:2rem; color:@hero_h@; padding:0;}
    .hero p {margin:6px 0 6px 0; color:@hero_p@; font-size:.98rem;}
    .byline {margin-top:10px; display:flex; flex-wrap:wrap; gap:8px 22px; font-size:.85rem; color:@hero_p@;}
    .byline b {color:@hero_h@; font-weight:650;}
    .pill {display:inline-block; padding:4px 12px; margin:0 8px 0 0; border-radius:999px;
        background:@pill_bg@; border:1px solid @pill_border@; color:@pill_text@; font-size:.76rem; font-weight:600;}

    .sec {display:flex; align-items:center; gap:14px; margin:6px 0 4px 0;}
    .sec .badge {background:@badge@; color:@badge_text@; font-weight:800; font-size:.85rem;
        padding:7px 12px; border-radius:10px; box-shadow:0 4px 14px @shadow@;}
    .sec .ttl {font-size:1.45rem; font-weight:720; color:@ttl@; letter-spacing:-.3px;}
    .kpi-head {font-size:.9rem; font-weight:700; color:@kpi_head@; text-transform:uppercase;
        letter-spacing:1px; margin:4px 0 8px 2px;}

    [data-testid="stPlotlyChart"] {
        border:1px solid @border@; border-radius:14px; overflow:hidden; box-shadow:0 6px 22px @shadow@;
    }

    .tbl-wrap {border:1px solid @border@; border-radius:10px; overflow:auto; box-shadow:0 4px 16px @shadow@;}
    .tbl-wrap table {width:100%; border-collapse:collapse; font-size:.9rem;}
    .tbl-wrap th {background:@table_head@; color:@kpi_label@; text-align:left; padding:9px 14px;
        font-size:.76rem; text-transform:uppercase; letter-spacing:.5px;}
    .tbl-wrap td {padding:9px 14px; color:@text2@; background:@table_row@; border-top:1px solid @border@;}
    .tbl-wrap tr:nth-child(even) td {background:@table_alt@;}

    div[data-testid="stDataFrame"] {border:1px solid @border@; border-radius:10px; overflow:hidden;}
    [data-testid="stExpander"] {border:1px solid @border@; border-radius:10px; background:@panel@;}
    [data-testid="stExpander"] summary {color:@text@;}
    /* native pop-ups: dropdown menus, calendar, app menu */
    [data-baseweb="popover"], [data-baseweb="popover"] > div,
    [data-baseweb="menu"], ul[role="listbox"], [data-baseweb="calendar"] {
        background-color:@input_bg@ !important; color:@input_text@ !important;
        border-color:@input_border@ !important;
    }
    [data-baseweb="popover"] li, [data-baseweb="menu"] li, li[role="option"],
    [data-baseweb="popover"] [role="option"] {
        background-color:@input_bg@ !important; color:@input_text@ !important;
    }
    li[role="option"]:hover, [data-baseweb="menu"] li:hover,
    li[role="option"][aria-selected="true"] {
        background-color:@tag_bg@ !important; color:@tag_text@ !important;
    }
    [data-baseweb="calendar"] *, [data-baseweb="datepicker"] * {
        background-color:transparent; color:@input_text@; border-color:@input_border@;
    }
    [data-baseweb="calendar"] [aria-selected="true"],
    [data-baseweb="calendar"] [aria-selected="true"] * {
        background-color:@accent@ !important; color:@badge_text@ !important;
    }
    [data-baseweb="calendar"] [role="gridcell"] > div:hover {background-color:@tag_bg@;}
    [data-baseweb="calendar"] svg {fill:@input_text@;}
    [data-baseweb="popover"] svg {fill:@input_text@;}

    /* expander + misc native blocks */
    [data-testid="stExpander"] details, [data-testid="stExpander"] summary,
    [data-testid="stExpanderDetails"] {background:transparent !important; color:@text@;}
    [data-testid="stExpander"] summary:hover {color:@accent@;}
    [data-testid="stAlert"] {color:@text@;}
</style>
"""

def build_css(theme):
    css = CSS_TEMPLATE
    for key, value in theme.items():
        if isinstance(value, str):
            css = css.replace(f"@{key}@", value)
    return css

# Active theme (set from the sidebar toggle; defaults to dark)
T = THEMES["dark"]
BLUE, GREEN, ORANGE, RED = T["blue"], T["green"], T["orange"], T["red"]
YEAR_COLORS = T["years"]

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DISCOUNT_BANDS = ["0%", "1-5%", "6-10%", "11-15%", "16-20%", ">20%"]

def apply_theme(name):
    """Switch the active palette and inject its CSS."""
    global T, BLUE, GREEN, ORANGE, RED, YEAR_COLORS
    T = THEMES[name]
    BLUE, GREEN, ORANGE, RED = T["blue"], T["green"], T["orange"], T["red"]
    YEAR_COLORS = T["years"]
    st.markdown(build_css(T), unsafe_allow_html=True)

def polish_chart(fig):
    """Apply consistent themed chart styling and legible axis labels."""
    fig.update_layout(
        template=T["plotly"],
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=12, color=T["c_font"]),
        paper_bgcolor=T["card_flat"],
        plot_bgcolor=T["card_flat"],
        title=dict(x=0.015, xanchor="left", font=dict(size=16, color=T["c_title"])),
        margin=dict(l=18, r=22, t=58, b=48),
        hoverlabel=dict(bgcolor=T["c_hover_bg"], bordercolor=T["c_hover_border"],
                        font=dict(color=T["c_hover_font"], size=12)),
        legend=dict(
            bgcolor=T["c_legend_bg"], bordercolor=T["c_legend_border"],
            borderwidth=0, font=dict(size=11, color=T["c_font"])
        ),
    )
    for axis in ("xaxis", "yaxis", "yaxis2"):
        current = getattr(fig.layout, axis, None)
        if current is not None:
            current.update(
                title_font=dict(size=12, color=T["c_font"]),
                tickfont=dict(size=11, color=T["c_tick"]),
                showline=True, linecolor=T["c_line"], linewidth=1,
                gridcolor=T["c_grid"], zerolinecolor=T["c_zero"],
                automargin=True,
            )
    return fig

def html_table(frame):
    """Render a small table as themed HTML so it follows the light/dark switch."""
    html = frame.to_html(index=False, border=0, escape=True)
    st.markdown(f'<div class="tbl-wrap">{html}</div>', unsafe_allow_html=True)

def year_tables(frame, dim, dim_label):
    """Two side-by-side tables: net sales by year, and profit margin (profit / net sales) by year."""
    sales = frame.pivot_table(index=dim, columns="Year", values="Net_Sales", aggfunc="sum", fill_value=0)
    profit = frame.pivot_table(index=dim, columns="Year", values="Profit", aggfunc="sum", fill_value=0)
    order = sales.sum(axis=1).sort_values(ascending=False).index
    sales, profit = sales.loc[order], profit.reindex(order).fillna(0)

    def margin_of(profit_part, sales_part):
        return profit_part.div(sales_part.replace(0, np.nan))

    sales_tbl = sales.copy()
    sales_tbl["Total"] = sales_tbl.sum(axis=1)
    sales_tbl.loc["Total"] = sales_tbl.sum(axis=0)
    sales_tbl = sales_tbl.apply(lambda col: col.map(money))

    profit_full = profit.copy()
    profit_full["All years"] = profit_full.sum(axis=1)
    profit_full.loc["Total"] = profit_full.sum(axis=0)
    sales_full = sales.copy()
    sales_full["All years"] = sales_full.sum(axis=1)
    sales_full.loc["Total"] = sales_full.sum(axis=0)
    margin_tbl = margin_of(profit_full, sales_full)
    margin_tbl = margin_tbl.apply(lambda col: col.map(lambda x: pct(x)))

    for tbl in (sales_tbl, margin_tbl):
        tbl.columns = [str(c) for c in tbl.columns]
        tbl.index.name = dim_label
    t1, t2 = st.columns(2)
    with t1:
        st.markdown(f'<div class="kpi-head">Net sales by {dim_label.lower()} and year (₹)</div>', unsafe_allow_html=True)
        html_table(sales_tbl.reset_index())
    with t2:
        st.markdown(f'<div class="kpi-head">Profit margin by {dim_label.lower()} and year (%)</div>', unsafe_allow_html=True)
        html_table(margin_tbl.reset_index())

def share_summary(frame, dim, dim_label):
    """Net sales (share), profit (share) and margin for each value of `dim`."""
    agg = aggregate(frame, dim).sort_values("Net_Sales", ascending=False)
    total_ns = agg["Net_Sales"].sum()
    total_pr = agg["Profit"].sum()
    out = pd.DataFrame({
        dim_label: agg[dim].astype(str),
        "Net sales (share)": [
            f"{money(n)} ({pct(n / total_ns, 0) if total_ns else '—'})" for n in agg["Net_Sales"]
        ],
        "Profit (share)": [
            f"{money(p)} ({pct(p / total_pr, 0) if total_pr else '—'})" for p in agg["Profit"]
        ],
        "Margin": agg["Profit_Margin"].map(lambda x: pct(x)),
    })
    return out

def insight_box(html):
    st.markdown(f'<div class="insight-card">{html}</div>', unsafe_allow_html=True)


def section_header(tag, title):
    st.markdown(f'<div class="sec"><span class="badge">{tag}</span>'
                f'<span class="ttl">{title}</span></div>', unsafe_allow_html=True)


def money(value):
    value = float(value or 0)
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1_000_000:
        return f"{sign}₹{value / 1_000_000:,.2f}M"
    if value >= 1_000:
        return f"{sign}₹{value / 1_000:,.1f}K"
    return f"{sign}₹{value:,.0f}"

def pct(value, digits=1):
    return f"{value * 100:.{digits}f}%" if pd.notna(value) else "—"

def reset_filters():
    """Reset every filter widget by writing its default back into session state."""
    base = load_data()
    st.session_state["filter_years"] = []
    st.session_state["filter_regions"] = []
    st.session_state["filter_categories"] = []
    st.session_state["filter_segments"] = []
    st.session_state["filter_date_range"] = (
        base["Order_Date"].min().date(), base["Order_Date"].max().date()
    )

@st.cache_data
def load_data():

    filepath = os.path.join(os.getcwd(), "cleaned_integrated_dataset.csv")
    raw = pd.read_csv(filepath)

    required = [
        "Order_ID", "Order_Date", "Region", "Quantity", "Unit_Price",
        "Discount_Pct", "Shipping_Cost", "Product_Name", "Category",
        "Subcategory", "Unit_Cost", "Customer_Segment",
    ]
    missing = [col for col in required if col not in raw.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    data = raw.copy()
    parsed_dates = pd.to_datetime(data["Order_Date"], errors="coerce")
    parsed_numeric = data[["Quantity", "Unit_Price", "Discount_Pct",
                           "Shipping_Cost", "Unit_Cost"]].apply(
        pd.to_numeric, errors="coerce"
    )
    source_quality = {
        "Source rows": len(raw),
        "Duplicate order IDs": int(raw["Order_ID"].duplicated().sum()),
        "Missing order IDs": int(raw["Order_ID"].isna().sum()),
        "Invalid/missing dates": int(parsed_dates.isna().sum()),
        "Rows with invalid/missing numeric values": int(parsed_numeric.isna().any(axis=1).sum()),
        "Discounts outside 0-100%": int(
            ((parsed_numeric["Discount_Pct"] < 0) |
             (parsed_numeric["Discount_Pct"] > 1)).sum()
        ),
    }
    data["Order_Date"] = parsed_dates
    numeric_cols = ["Quantity", "Unit_Price", "Discount_Pct",
                    "Shipping_Cost", "Unit_Cost"]
    for col in numeric_cols:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=["Order_Date"] + numeric_cols)

    # Use the standardised category field supplied in your CSV, if present.
    if "Fixed Category" in data.columns:
        data["Category_Clean"] = data["Fixed Category"].fillna(data["Category"])
    else:
        category_map = {
            "Tech": "Technology",
            "Office Suply": "Office Supplies",
            "Office Suppllies": "Office Supplies",
        }
        data["Category_Clean"] = data["Category"].replace(category_map)

    # Net Sales = (Quantity x Unit Price) - Discount
    # Profit = Net Sales - COGS - Shipping Cost
    data["Gross_Sales"] = data["Quantity"] * data["Unit_Price"]
    data["Discount_Amount"] = data["Gross_Sales"] * data["Discount_Pct"]
    data["Net_Sales"] = data["Gross_Sales"] - data["Discount_Amount"]
    data["COGS"] = data["Quantity"] * data["Unit_Cost"]
    data["Profit"] = data["Net_Sales"] - data["COGS"] - data["Shipping_Cost"]
    data["Profit_Margin"] = np.where(
        data["Net_Sales"].ne(0), data["Profit"] / data["Net_Sales"], np.nan
    )
    data["Year"] = data["Order_Date"].dt.year
    data["Month_Num"] = data["Order_Date"].dt.month
    data["Month"] = data["Order_Date"].dt.strftime("%b")
    data["Quarter"] = "Q" + data["Order_Date"].dt.quarter.astype(str)

    def discount_band(discount):
        if discount == 0:
            return "0%"
        if discount <= .05:
            return "1-5%"
        if discount <= .10:
            return "6-10%"
        if discount <= .15:
            return "11-15%"
        if discount <= .20:
            return "16-20%"
        return ">20%"

    data["Discount_Band"] = data["Discount_Pct"].apply(discount_band)
    data.attrs["source_quality"] = source_quality
    return data

st.markdown("""
<div class="hero">
  <h1>BITS Retail &nbsp;|&nbsp; Sales &amp; Profitability</h1>
  <p>Retail performance overview, 2024 - 2026. Insights and charts respond to every filter.</p>
  <div class="byline"><span>Submitted by: <b>Anjali Garg</b></span><span>Student ID: <b>2026EM1100208</b></span></div>
</div>
""", unsafe_allow_html=True)
#   <span class="pill">📅 2024 – 2026</span><span class="pill">₹ Values in INR</span><span class="pill">⚡ Live insights</span>

try:
    df = load_data()
except Exception as exc:
    st.error(str(exc))
    st.stop()

years = sorted(df["Year"].dropna().unique().tolist())
regions = sorted(df["Region"].dropna().unique().tolist())
categories = sorted(df["Category_Clean"].dropna().unique().tolist())
segments = sorted(df["Customer_Segment"].dropna().unique().tolist())
min_date, max_date = df["Order_Date"].min().date(), df["Order_Date"].max().date()

# ----------------------------- Filters (left sidebar) -----------------------------
if "filter_date_range" not in st.session_state:
    st.session_state["filter_date_range"] = (min_date, max_date)

with st.sidebar:
    light_mode = st.toggle("☀️ Light theme", key="light_mode")
    apply_theme("light" if light_mode else "dark")
    st.markdown('<div class="side-title">🎛️ Filters</div>'
                '<div class="side-sub">Leave a dropdown empty to include everything.</div>',
                unsafe_allow_html=True)
    selected_years = st.multiselect("Year", years, key="filter_years", placeholder="All years")
    selected_regions = st.multiselect("Region", regions, key="filter_regions", placeholder="All regions")
    selected_categories = st.multiselect("Category", categories, key="filter_categories", placeholder="All categories")
    selected_segments = st.multiselect("Customer segment", segments, key="filter_segments", placeholder="All segments")
    date_range = st.date_input(
        "Order date range",
        min_value=min_date, max_value=max_date, key="filter_date_range"
    )
    # st.divider()
    st.button("↺  Reset filters", use_container_width=True, on_click=reset_filters)

# An empty multiselect means "no restriction" (all values)
selected_years = selected_years or years
selected_regions = selected_regions or regions
selected_categories = selected_categories or categories
selected_segments = selected_segments or segments

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = df[
    df["Year"].isin(selected_years)
    & df["Region"].isin(selected_regions)
    & df["Category_Clean"].isin(selected_categories)
    & df["Customer_Segment"].isin(selected_segments)
    & df["Order_Date"].dt.date.between(start_date, end_date)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters. Change one or more filters.")
    st.stop()

# Common aggregation
def aggregate(frame, by):
    result = frame.groupby(by, dropna=False).agg(
        Orders=("Order_ID", "nunique"),
        Gross_Sales=("Gross_Sales", "sum"),
        Discount_Amount=("Discount_Amount", "sum"),
        Net_Sales=("Net_Sales", "sum"),
        Profit=("Profit", "sum"),
        COGS=("COGS", "sum"),
        Shipping=("Shipping_Cost", "sum"),
    ).reset_index()
    result["Profit_Margin"] = np.where(
        result["Net_Sales"].ne(0), result["Profit"] / result["Net_Sales"], np.nan
    )
    result["Avg_Order_Value"] = np.where(
        result["Orders"].ne(0), result["Net_Sales"] / result["Orders"], np.nan
    )
    result["Avg_Discount"] = np.where(
        result["Gross_Sales"].ne(0),
        result["Discount_Amount"] / result["Gross_Sales"], np.nan
    )
    return result

total_sales = filtered["Net_Sales"].sum()
total_profit = filtered["Profit"].sum()
total_discount = filtered["Discount_Amount"].sum()
gross_sales = filtered["Gross_Sales"].sum()
loss_orders = int((filtered["Profit"] < 0).sum())
margin = total_profit / total_sales if total_sales else 0
avg_discount = total_discount / gross_sales if gross_sales else 0

st.markdown('<div class="kpi-head">Performance at a glance</div>', unsafe_allow_html=True)
kpis = st.columns(6)
kpi_values = [
    ("Net sales", money(total_sales)),
    ("Profit", money(total_profit)),
    ("Profit margin", pct(margin)),
    ("Orders", f"{filtered['Order_ID'].nunique():,}"),
    ("Average discount", pct(avg_discount)),
    ("Loss-making orders", f"{loss_orders:,} ({pct(loss_orders / len(filtered), 0)})"),
]
for col, (label, value) in zip(kpis, kpi_values):
    col.metric(label, value)

st.caption(f"Showing {len(filtered):,} rows from {filtered['Order_Date'].min():%d %b %Y} "
           f"to {filtered['Order_Date'].max():%d %b %Y}. All metrics respond to the filters.")

# ----------------------------- Q1 -----------------------------
st.divider()
# section_header("Q1", "How have sales changed from 2024 to 2026?")
section_header("Q1", "Sales Trend & Insights")

# --- compute first, so the insight can sit above the charts ---
annual = aggregate(filtered, "Year").sort_values("Year")
month_rank = filtered.groupby("Month")["Net_Sales"].sum().reindex(MONTHS).dropna()
if len(annual) > 1 and int(annual.iloc[-1]["Year"]) - int(annual.iloc[-2]["Year"]) == 1:
    previous_sales = annual.iloc[-2]["Net_Sales"]
    latest_growth = (
        annual.iloc[-1]["Net_Sales"] / previous_sales - 1
        if previous_sales else np.nan
    )
    growth_text = f"<p>Latest year-on-year sales change: <b>{pct(latest_growth)}</b>.</p>"
elif len(annual) > 1:
    growth_text = "Year-on-year growth is unavailable because the selected years are not consecutive."
else:
    growth_text = "Select at least two consecutive years to calculate year-on-year growth."
q4_share = filtered.loc[filtered["Quarter"] == "Q4", "Net_Sales"].sum() / total_sales if total_sales else 0
peak_month = month_rank.idxmax() if not month_rank.empty else "—"
quarter_sales = filtered.groupby("Quarter")["Net_Sales"].sum().reindex(["Q1", "Q2", "Q3", "Q4"]).dropna()
best_quarter = quarter_sales.idxmax() if not quarter_sales.empty else "—"
weak_quarter = quarter_sales.idxmin() if not quarter_sales.empty else "—"
quarter_share = quarter_sales / total_sales if total_sales else quarter_sales * 0

insight_box(
    f"<b>Live sales story</b><br>{growth_text} "
    f"<b>{best_quarter}</b> is the strongest quarter ({pct(quarter_share.get(best_quarter, 0), 0)} of sales), "
    f"while <b>{weak_quarter}</b> is the weakest. Q4 contributes <b>{pct(q4_share, 0)}</b> of selected sales. "
    f"The strongest month by sales is <b>{peak_month}</b>. "
    f"These insights recalculate whenever the filters change."
)

def change_vs(frame, period_col, value_col, lag):
    """% change of value_col versus the same frame `lag` periods earlier.
    Returns NaN where the earlier period is missing from the selection."""
    lookup = frame.set_index(period_col)[value_col]
    prev = frame[period_col].map(lambda p: lookup.get(p - lag, np.nan))
    change = (frame[value_col] - prev) / prev.abs()
    return change.replace([np.inf, -np.inf], np.nan)

def fmt_change(series):
    return series.map(lambda x: "—" if pd.isna(x) else f"{x * 100:+.1f}%")

c1, c2 = st.columns(2)
with c1:
    monthly = (filtered.groupby(["Year", "Month_Num"], as_index=False)
               .agg(Net_Sales=("Net_Sales", "sum")))
    monthly["Period"] = monthly["Year"] * 12 + monthly["Month_Num"]
    monthly["MoM"] = fmt_change(change_vs(monthly, "Period", "Net_Sales", 1))
    monthly["YoY"] = fmt_change(change_vs(monthly, "Period", "Net_Sales", 12))
    monthly["Month"] = monthly["Month_Num"].map(lambda x: MONTHS[int(x)-1])
    monthly["Year"] = monthly["Year"].astype(str)
    fig = px.line(monthly, x="Month", y="Net_Sales", color="Year",
                  markers=True, category_orders={"Month": MONTHS},
                  color_discrete_map={str(k): v for k, v in YEAR_COLORS.items()},
                  custom_data=["MoM", "YoY"],
                  title="Monthly net sales by year (₹)")
    fig.update_traces(hovertemplate=(
        "<b>%{x}</b><br>Net sales: ₹%{y:,.0f}<br>"
        "MoM: %{customdata[0]}<br>YoY: %{customdata[1]}<extra>%{fullData.name}</extra>"))
    fig.update_layout(legend_title_text="", yaxis_title="Net sales (INR ₹)", xaxis_title="Order month")
    st.plotly_chart(polish_chart(fig), use_container_width=True)

with c2:
    quarterly = (filtered.groupby(["Year", "Quarter"], as_index=False)
                 .agg(Net_Sales=("Net_Sales", "sum")))
    quarterly["Period"] = quarterly["Year"] * 4 + quarterly["Quarter"].str[1].astype(int)
    quarterly["QoQ"] = fmt_change(change_vs(quarterly, "Period", "Net_Sales", 1))
    quarterly["YoY"] = fmt_change(change_vs(quarterly, "Period", "Net_Sales", 4))
    quarterly["Year"] = quarterly["Year"].astype(str)
    fig = px.line(quarterly, x="Quarter", y="Net_Sales", color="Year",
                  markers=True, category_orders={"Quarter": ["Q1", "Q2", "Q3", "Q4"]},
                  color_discrete_map={str(k): v for k, v in YEAR_COLORS.items()},
                  custom_data=["QoQ", "YoY"],
                  title="Quarterly net sales trend by year (₹)")
    fig.update_traces(hovertemplate=(
        "<b>%{x}</b><br>Net sales: ₹%{y:,.0f}<br>"
        "QoQ: %{customdata[0]}<br>YoY: %{customdata[1]}<extra>%{fullData.name}</extra>"))
    fig.update_layout(legend_title_text="", yaxis_title="Net sales (INR ₹)", xaxis_title="Order quarter")
    st.plotly_chart(polish_chart(fig), use_container_width=True)

annual_chart = annual.copy()
annual_chart["Sales_YoY"] = fmt_change(change_vs(annual_chart, "Year", "Net_Sales", 1))
annual_chart["Profit_YoY"] = fmt_change(change_vs(annual_chart, "Year", "Profit", 1))
fig = go.Figure()
fig.add_bar(x=annual_chart["Year"].astype(str), y=annual_chart["Net_Sales"], name="Net sales",
            marker_color=BLUE, customdata=annual_chart["Sales_YoY"],
            hovertemplate="<b>%{x}</b><br>Net sales: ₹%{y:,.0f}<br>YoY: %{customdata}<extra></extra>")
fig.add_bar(x=annual_chart["Year"].astype(str), y=annual_chart["Profit"], name="Profit",
            marker_color=GREEN, customdata=annual_chart["Profit_YoY"],
            hovertemplate="<b>%{x}</b><br>Profit: ₹%{y:,.0f}<br>YoY: %{customdata}<extra></extra>")
fig.add_trace(go.Scatter(x=annual_chart["Year"].astype(str),
                         y=annual_chart["Profit_Margin"] * 100,
                         name="Profit margin (%)", mode="lines+markers",
                         yaxis="y2", line=dict(color=ORANGE, width=3),
                         hovertemplate="<b>%{x}</b><br>Profit margin: %{y:.1f}%<extra></extra>"))
fig.update_layout(title="Annual sales, profit and profit margin",
                  barmode="group", xaxis_title="Order year", yaxis_title="Amount (INR ₹)",
                  yaxis2=dict(title="Margin (%)", overlaying="y", side="right"),
                  legend_title_text="")
st.plotly_chart(polish_chart(fig), use_container_width=True)

# ----------------------------- Q2 -----------------------------
st.divider()
# section_header("Q2", "Which regions lead and lag?")
section_header("Q2", "Regional Performance")

region = aggregate(filtered, "Region").sort_values("Net_Sales", ascending=False)
if len(region):
    best_sales = region.iloc[0]
    low_sales = region.iloc[-1]
    best_margin = region.loc[region["Profit_Margin"].idxmax()]
    low_margin = region.loc[region["Profit_Margin"].idxmin()]
    best_profit = region.loc[region["Profit"].idxmax()]
    high_discount = region.loc[region["Avg_Discount"].idxmax()]
    insight_box(
        f"<b>Live regional comparison</b><br>Sales leader: <b>{best_sales['Region']} ({money(best_sales['Net_Sales'])})</b>; "
        f"lowest sales: <b>{low_sales['Region']} ({money(low_sales['Net_Sales'])})</b>. "
        f"Profit leader: <b>{best_profit['Region']} ({money(best_profit['Profit'])})</b>. "
        f"Best margin: <b>{best_margin['Region']} ({pct(best_margin['Profit_Margin'])})</b>; "
        f"weakest margin: <b>{low_margin['Region']} ({pct(low_margin['Profit_Margin'])})</b>. "
        f"Highest average discount: <b>{high_discount['Region']} ({pct(high_discount['Avg_Discount'])})</b>. "
        f"Compare the leaders to see whether sales scale is translating into profit."
    )

c1, c2 = st.columns(2)
with c1:
    fig = go.Figure()
    fig.add_bar(x=region["Region"], y=region["Net_Sales"], name="Net sales", marker_color=BLUE)
    fig.add_bar(x=region["Region"], y=region["Profit"], name="Profit", marker_color=GREEN)
    fig.update_layout(title="Net sales and profit by region (₹)", barmode="group",
                      xaxis_title="Region", yaxis_title="Amount (INR ₹)", legend_title_text="")
    st.plotly_chart(polish_chart(fig), use_container_width=True)
with c2:
    plot_region = region.melt(id_vars="Region",
                              value_vars=["Profit_Margin", "Avg_Discount"],
                              var_name="Metric", value_name="Rate")
    plot_region["Metric"] = plot_region["Metric"].map(
        {"Profit_Margin": "Profit margin", "Avg_Discount": "Average discount"})
    fig = px.bar(plot_region, x="Region", y="Rate", color="Metric", barmode="group",
                 title="Profit margin vs average discount by region")
    fig.update_layout(yaxis_tickformat=".0%", yaxis_title="Rate (%)", xaxis_title="Region",
                      legend_title_text="")
    st.plotly_chart(polish_chart(fig), use_container_width=True)

year_tables(filtered, "Region", "Region")

# ----------------------------- Q3 -----------------------------
st.divider()
# section_header("Q3", "Which categories and subcategories contribute most?")
section_header("Q3", "Product Category & Customer Mix")

category = aggregate(filtered, "Category_Clean").sort_values("Net_Sales", ascending=False)
subcategory = aggregate(filtered, ["Category_Clean", "Subcategory"]).sort_values("Net_Sales")
segment = aggregate(filtered, "Customer_Segment").sort_values("Net_Sales", ascending=False)

if not category.empty and not subcategory.empty:
    top_cat = category.iloc[0]
    top_sub = subcategory.iloc[-1]
    low_sub = subcategory.iloc[0]
    top_segment = segment.iloc[0]
    low_segment_margin = segment.loc[segment["Profit_Margin"].idxmin()]
    best_sub_margin = subcategory.loc[subcategory["Profit_Margin"].idxmax()]
    insight_box(
        f"<b>Live product and customer mix</b><br>Top category: <b>{top_cat['Category_Clean']}</b> "
        f"({pct(top_cat['Net_Sales'] / total_sales, 0)} of selected sales). "
        f"Top subcategory: <b>{top_sub['Category_Clean']} - {top_sub['Subcategory']}</b>; "
        f"lowest by sales: <b>{low_sub['Category_Clean']} - {low_sub['Subcategory']}</b>. "
        f"Best subcategory margin: <b>{best_sub_margin['Category_Clean']} - {best_sub_margin['Subcategory']} "
        f"({pct(best_sub_margin['Profit_Margin'])})</b>. "
        f"Largest customer segment by sales: <b>{top_segment['Customer_Segment']}</b>; "
        f"lowest segment margin: <b>{low_segment_margin['Customer_Segment']} "
        f"({pct(low_segment_margin['Profit_Margin'])})</b>."
    )

c1, c2 = st.columns(2)
with c1:
    fig = go.Figure()
    fig.add_bar(x=category["Category_Clean"], y=category["Net_Sales"], name="Net sales",
                marker_color=BLUE)
    fig.add_bar(x=category["Category_Clean"], y=category["Profit"], name="Profit",
                marker_color=GREEN)
    fig.update_layout(title="Net sales and profit by category", barmode="group",
                      xaxis_title="Product category", yaxis_title="Amount (INR ₹)", legend_title_text="")
    st.plotly_chart(polish_chart(fig), use_container_width=True)
with c2:
    subcategory["Label"] = subcategory["Category_Clean"] + " - " + subcategory["Subcategory"]
    fig = go.Figure()
    fig.add_bar(y=subcategory["Label"], x=subcategory["Net_Sales"], name="Net sales",
                orientation="h", marker_color=BLUE)
    fig.add_bar(y=subcategory["Label"], x=subcategory["Profit"], name="Profit",
                orientation="h", marker_color=GREEN)
    fig.update_layout(title="Net sales and profit by subcategory", barmode="group",
                      xaxis_title="Amount (INR ₹)", yaxis_title="Category and subcategory", legend_title_text="",
                      height=max(380, 32 * len(subcategory)))
    st.plotly_chart(polish_chart(fig), use_container_width=True)

fig = go.Figure()
fig.add_bar(x=segment["Customer_Segment"], y=segment["Net_Sales"], name="Net sales",
            marker_color=BLUE)
fig.add_bar(x=segment["Customer_Segment"], y=segment["Profit"], name="Profit",
            marker_color=GREEN)
fig.update_layout(title="Net sales and profit by customer segment", barmode="group",
                  xaxis_title="Customer segment", yaxis_title="Amount (INR ₹)", legend_title_text="")
st.plotly_chart(polish_chart(fig), use_container_width=True)

s1, s2 = st.columns(2)
with s1:
    st.markdown('<div class="kpi-head">Category summary</div>', unsafe_allow_html=True)
    html_table(share_summary(filtered, "Category_Clean", "Category"))
with s2:
    st.markdown('<div class="kpi-head">Customer segment summary</div>', unsafe_allow_html=True)
    html_table(share_summary(filtered, "Customer_Segment", "Customer segment"))

# year_tables(filtered, "Category_Clean", "Category")

# ----------------------------- Q4 -----------------------------
st.divider()
# section_header("Q4", "What is the relationship between discounts and profitability?")
section_header("Q4", "Discount vs Profitability")

discount = aggregate(filtered, "Discount_Band")
discount["Discount_Band"] = pd.Categorical(discount["Discount_Band"],
                                             categories=DISCOUNT_BANDS, ordered=True)
discount = discount.sort_values("Discount_Band")

if len(filtered) >= 3 and filtered["Discount_Pct"].nunique() > 1 and filtered["Profit_Margin"].nunique() > 1:
    discount_corr = filtered["Discount_Pct"].corr(filtered["Profit_Margin"])
else:
    discount_corr = np.nan

if not discount.empty:
    weakest_discount = discount.loc[discount["Profit_Margin"].idxmin()]
    strongest_discount = discount.loc[discount["Profit_Margin"].idxmax()]
    if pd.notna(discount_corr):
        corr_text = (f"Correlation between order discount and order profit margin: "
                     f"<b>{discount_corr:.2f}</b>. ")
    else:
        corr_text = "Not enough variation in the current selection to calculate correlation. "
    insight_box(
        f"<b>Live discount and profitability signal</b><br>{corr_text}"
        f"The weakest margin is in the <b>{weakest_discount['Discount_Band']}</b> band "
        f"({pct(weakest_discount['Profit_Margin'])}); the strongest is in the "
        f"<b>{strongest_discount['Discount_Band']}</b> band "
        f"({pct(strongest_discount['Profit_Margin'])}). "
        f"Correlation describes association, not causation."
    )

c1, c2 = st.columns(2)
with c1:
    fig = px.bar(discount, x="Discount_Band", y="Profit_Margin",
                 title="Profit margin by discount band",
                 color="Profit_Margin", color_continuous_scale=T["scale"])
    fig.update_layout(xaxis_title="Order discount band", yaxis_title="Profit margin (%)",
                      yaxis_tickformat=".0%", coloraxis_showscale=False)
    st.plotly_chart(polish_chart(fig), use_container_width=True)
with c2:
    scatter = filtered.copy()
    scatter["Profit_Margin_Pct"] = scatter["Profit_Margin"] * 100
    scatter["Discount_Pct_Display"] = scatter["Discount_Pct"] * 100
    fig = px.scatter(scatter, x="Discount_Pct_Display", y="Profit_Margin_Pct",
                     color="Category_Clean", hover_data=["Order_ID", "Product_Name",
                     "Net_Sales", "Profit"], title="Each order: discount % vs profit margin %",
                     opacity=.65)
    fig.update_layout(xaxis_title="Discount applied per order (%)", yaxis_title="Order profit margin (%)")
    st.plotly_chart(polish_chart(fig), use_container_width=True)

st.subheader("Discount band summary")
discount_table = discount[["Discount_Band", "Orders", "Net_Sales", "Profit",
                           "Profit_Margin", "Avg_Order_Value"]].copy()
discount_table["Profit_Margin"] = discount_table["Profit_Margin"].map(lambda x: pct(x))
discount_table["Avg_Order_Value"] = discount_table["Avg_Order_Value"].map(money)
discount_table["Net_Sales"] = discount_table["Net_Sales"].map(money)
discount_table["Profit"] = discount_table["Profit"].map(money)
discount_table.columns = ["Discount band", "Orders", "Net sales", "Profit",
                          "Profit margin", "Average order value"]
html_table(discount_table)

# ----------------------------- Q5 -----------------------------
st.divider()
# section_header("Q5", "Two actions to prioritise")
section_header("Q5", "Two actions to prioritise")

# Action 1: evaluate a 15% discount guardrail using the selected orders.
high_discount_orders = filtered[filtered["Discount_Pct"] > .15]
high_discount_sales = high_discount_orders["Net_Sales"].sum()
high_discount_profit = high_discount_orders["Profit"].sum()
high_discount_loss_count = int((high_discount_orders["Profit"] < 0).sum())
potential_discount_recovery = (
    high_discount_orders["Gross_Sales"] * (high_discount_orders["Discount_Pct"] - .15)
).sum()
discount_share_sales = high_discount_sales / total_sales if total_sales else 0
discount_share_profit = high_discount_profit / total_profit if total_profit else 0

# Action 2: customer attach-rate opportunity. Keep this scoped to technology buyers.
customer_col = "Customer_ID" if "Customer_ID" in filtered.columns else None
tech_accessories = filtered[
    (filtered["Category_Clean"] == "Technology") &
    (filtered["Subcategory"].astype(str).str.lower() == "accessories")
]
tech_core = filtered[
    (filtered["Category_Clean"] == "Technology") &
    (filtered["Subcategory"].astype(str).str.lower().isin(["computers", "phones"]))
]
accessory_margin = (
    tech_accessories["Profit"].sum() / tech_accessories["Net_Sales"].sum()
    if tech_accessories["Net_Sales"].sum() else np.nan
)
core_margin = (
    tech_core["Profit"].sum() / tech_core["Net_Sales"].sum()
    if tech_core["Net_Sales"].sum() else np.nan
)
if customer_col and not tech_core.empty:
    core_customers = set(tech_core[customer_col].dropna().unique())
    accessory_customers = set(tech_accessories[customer_col].dropna().unique())
    attached_customers = core_customers & accessory_customers
    attach_rate = len(attached_customers) / len(core_customers) if core_customers else np.nan
    attachable_customers = len(core_customers - accessory_customers)
else:
    attach_rate, attachable_customers = np.nan, 0

rec_cols = st.columns(2, border=True)
with rec_cols[0]:
    st.subheader("1 · Set a discount review threshold")
    if len(high_discount_orders):
        st.markdown(
            f"Orders discounted **above 15%**: **{len(high_discount_orders):,}** "
            f"({pct(len(high_discount_orders) / len(filtered), 1)} of selected orders). "
            f"They contribute **{money(high_discount_sales)}** in net sales "
            f"({pct(discount_share_sales)} of sales) and **{money(high_discount_profit)}** in profit. "
            f"**{high_discount_loss_count}** of these orders are loss-making."
        )
        st.markdown(
            f"Reducing the discount on these orders to 15%, assuming quantities and order volume stay unchanged, "
            f"would recover up to **{money(potential_discount_recovery)}** before any customer response."
        )
        st.caption("This is a scenario estimate, not a forecast. Pilot with a controlled test and monitor conversion.")
    else:
        st.write("No orders above 15% discount appear in the current filter selection. The threshold is a review trigger, not an automatic pricing rule.")

with rec_cols[1]:
    st.subheader("2 · Improve technology accessory attachment")
    if pd.notna(attach_rate):
        st.markdown(
            f"**{len(core_customers):,}** customers purchased a computer or phone. "
            f"**{len(attached_customers):,}** also purchased a technology accessory "
            f"(attach rate **{pct(attach_rate)}**). "
            f"That leaves **{attachable_customers:,}** core-product customers without a recorded accessory purchase."
        )
        st.markdown(
            f"Technology accessories currently have a **{pct(accessory_margin)}** margin, "
            f"compared with **{pct(core_margin)}** for computers and phones."
        )
        st.caption("Test relevant bundles (for example, laptop + mouse/dock) and measure incremental profit, not just units.")
    else:
        st.write("The current selection does not contain enough computer/phone customer records to calculate an accessory attach rate.")

# ----------------------------- Detail / data quality -----------------------------
with st.expander("View filtered order-level data"):
    display_cols = ["Order_ID", "Order_Date", "Region", "Category_Clean",
                    "Subcategory", "Product_Name", "Customer_Segment",
                    "Quantity", "Gross_Sales", "Discount_Amount", "Net_Sales",
                    "COGS", "Shipping_Cost", "Profit", "Profit_Margin"]
    table_rows = filtered[display_cols].sort_values("Order_Date", ascending=False).head(5).copy()
    table_rows["Order_Date"] = table_rows["Order_Date"].dt.strftime("%d %b %Y")
    for col in ["Gross_Sales", "Discount_Amount", "Net_Sales", "COGS", "Shipping_Cost", "Profit"]:
        table_rows[col] = table_rows[col].round(2)
    table_rows["Profit_Margin"] = table_rows["Profit_Margin"].map(lambda x: pct(x))
    st.caption(f"Showing the latest {len(table_rows):,} of {len(filtered):,} rows. "
               "Download the CSV below for the full filtered data.")
    html_table(table_rows)
    csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data as CSV", csv_bytes,
                       file_name="bits_retail_filtered_data.csv", mime="text/csv")

with st.expander("Data definitions and quality checks"):
    st.markdown("""
    - **Gross sales:** Quantity x Unit price.
    - **Discount amount:** Gross sales x Discount percentage.
    - **Net sales:** Gross sales - Discount amount.
    - **COGS:** Quantity x Unit cost.
    - **Profit:** Net sales - COGS - shipping cost.
    - **Profit margin:** Profit ÷ Net sales.
    - Shipping cost is treated as an order-level cost and is not multiplied by quantity.
    - The supplied `Fixed Category` field is used for standardised category labels when available.
    """)
    source_quality = df.attrs.get("source_quality", {})
    quality = pd.DataFrame({
        "Check": [
            "Rows in source file", "Rows retained after required-field cleaning",
            "Unique order IDs in retained data", "Duplicate order IDs in source",
            "Missing order IDs in source", "Invalid/missing dates in source",
            "Rows with invalid/missing numeric values",
            "Discounts outside 0-100% (source)",
        ],
        "Result": [
            f"{source_quality.get('Source rows', len(df)):,}",
            f"{len(df):,}", f"{df['Order_ID'].nunique():,}",
            f"{source_quality.get('Duplicate order IDs', 0):,}",
            f"{source_quality.get('Missing order IDs', 0):,}",
            f"{source_quality.get('Invalid/missing dates', 0):,}",
            f"{source_quality.get('Rows with invalid/missing numeric values', 0):,}",
            f"{source_quality.get('Discounts outside 0-100%', 0):,}",
        ]
    })
    html_table(quality)

st.caption("BITS Retail Dashboard | Built with Streamlit, Pandas and Plotly")
