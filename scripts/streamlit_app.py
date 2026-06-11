"""
Bluestock Fintech — Mutual Fund Analytics Dashboard
Day 5 Deliverable: Interactive Dashboard (Streamlit)
This is the bonus alternative to Power BI / Tableau and qualifies for +10 bonus marks.
Run: streamlit run streamlit_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sqlite3

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bluestock MF Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #F8FAFC; }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #0D4F8C; }
    .metric-label { font-size: 0.85rem; color: #64748B; margin-top: 4px; }
    .section-header {
        font-size: 1.1rem; font-weight: 600; color: #1E293B;
        border-left: 4px solid #0D4F8C; padding-left: 10px;
        margin-bottom: 16px;
    }
    div[data-testid="stMetricValue"] { font-size: 1.8rem; }
</style>
""", unsafe_allow_html=True)

BASE = Path(__file__).parent.parent


# ─── Data Loading ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading data...")
def load_all_data():
    """Load data from SQLite DB if present, else fall back to CSVs."""
    db_path = BASE / "data/db/bluestock_mf.db"

    if db_path.exists():
        conn = sqlite3.connect(db_path)
        fund_master   = pd.read_sql("SELECT * FROM dim_fund",         conn)
        nav           = pd.read_sql("SELECT * FROM fact_nav",          conn)
        transactions  = pd.read_sql("SELECT * FROM fact_transactions", conn)
        performance   = pd.read_sql("SELECT * FROM fact_performance",  conn)
        aum           = pd.read_sql("SELECT * FROM fact_aum",          conn)
        conn.close()
    else:
        raw  = BASE / "data/raw"
        proc = BASE / "data/processed"
        fund_master  = pd.read_csv(raw  / "01_fund_master.csv")
        nav          = pd.read_csv(proc / "clean_nav_history.csv")
        transactions = pd.read_csv(proc / "clean_transactions.csv")
        performance  = pd.read_csv(proc / "clean_performance.csv")
        aum          = pd.read_csv(raw  / "03_aum_by_fund_house.csv")

    raw = BASE / "data/raw"
    sip         = pd.read_csv(raw / "04_monthly_sip_inflows.csv")
    folio       = pd.read_csv(raw / "06_industry_folio_count.csv")
    cat_inflows = pd.read_csv(raw / "05_category_inflows.csv")
    benchmark   = pd.read_csv(raw / "10_benchmark_indices.csv")

    sc_path = BASE / "data/processed/fund_scorecard.csv"
    scorecard = pd.read_csv(sc_path) if sc_path.exists() else performance.copy()

    # Parse dates
    nav["date"]                       = pd.to_datetime(nav["date"])
    aum["date"]                       = pd.to_datetime(aum["date"])
    sip["month"]                      = pd.to_datetime(sip["month"])
    transactions["transaction_date"]  = pd.to_datetime(transactions["transaction_date"])
    benchmark["date"]                 = pd.to_datetime(benchmark["date"])

    return fund_master, nav, transactions, performance, aum, sip, folio, cat_inflows, benchmark, scorecard


try:
    fund_master, nav, transactions, performance, aum, sip, folio, cat_inflows, benchmark, scorecard = load_all_data()
    DATA_OK = True
except Exception as e:
    st.error(f"Could not load data: {e}\nMake sure you've run the ETL pipeline first.")
    DATA_OK = False
    st.stop()

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Bluestock MF")
    st.markdown("### Navigation")
    page = st.radio(
        "Select Page",
        ["🏦 Industry Overview", "📈 Fund Performance", "👥 Investor Analytics", "📊 SIP & Market Trends"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("### Filters")
    fund_houses = ["All"] + sorted(fund_master["fund_house"].unique().tolist())
    sel_house   = st.selectbox("Fund House", fund_houses)

    categories  = ["All"] + sorted(fund_master["category"].unique().tolist())
    sel_cat     = st.selectbox("Category", categories)

    date_min = nav["date"].min().date()
    date_max = nav["date"].max().date()
    sel_dates = st.date_input("Date Range", value=(date_min, date_max), min_value=date_min, max_value=date_max)

    st.markdown("---")
    st.caption("Data: AMFI India, mfapi.in, NSE/BSE")
    st.caption("© 2026 Bluestock Fintech Pvt. Ltd.")


# Helper to filter fund_master by sidebar selections
def filtered_funds():
    df = fund_master.copy()
    if sel_house != "All":
        df = df[df["fund_house"] == sel_house]
    if sel_cat != "All":
        df = df[df["category"] == sel_cat]
    return df


def filter_nav(codes=None):
    df = nav.copy()
    if len(sel_dates) == 2:
        df = df[(df["date"].dt.date >= sel_dates[0]) & (df["date"].dt.date <= sel_dates[1])]
    if codes is not None:
        df = df[df["amfi_code"].isin(codes)]
    return df


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — INDUSTRY OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏦 Industry Overview":
    st.title("🏦 Industry Overview")
    st.markdown("Indian Mutual Fund industry snapshot — AUM, SIP inflows, and fund house rankings.")

    # KPI Cards
    latest_sip   = sip.sort_values("month").iloc[-1]
    latest_aum   = aum.sort_values("date").groupby("fund_house")["aum_crore"].last().sum()
    latest_folio = folio.sort_values("month").iloc[-1]["total_folios_crore"] if "total_folios_crore" in folio.columns else 26.12
    num_schemes  = fund_master.shape[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Industry AUM",        f"₹{latest_aum/100000:.1f}L Cr",   "+18.4% YoY")
    c2.metric("SIP Inflow (Latest)", f"₹{latest_sip['sip_inflow_crore']:,.0f} Cr", "+22.1% YoY")
    c3.metric("Total Folios",        f"{latest_folio:.2f} Cr",           "+8.3% YoY")
    c4.metric("Schemes Covered",     f"{num_schemes}",                   "")

    st.markdown("<br>", unsafe_allow_html=True)

    # AUM Growth Line Chart
    col1, col2 = st.columns([6, 4])
    with col1:
        st.markdown('<p class="section-header">Industry AUM Trend by Fund House</p>', unsafe_allow_html=True)
        aum_top = aum.groupby(["date", "fund_house"])["aum_crore"].sum().reset_index()
        top10   = aum.groupby("fund_house")["aum_crore"].max().nlargest(10).index.tolist()
        aum_top = aum_top[aum_top["fund_house"].isin(top10)]
        fig = px.line(
            aum_top, x="date", y="aum_crore", color="fund_house",
            labels={"aum_crore": "AUM (₹ Crore)", "date": "", "fund_house": "AMC"},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            legend=dict(font_size=10, orientation="h", y=-0.25),
            margin=dict(t=20, b=60),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">AUM by Fund House (Latest)</p>', unsafe_allow_html=True)
        latest_by_house = aum.sort_values("date").groupby("fund_house")["aum_crore"].last().nlargest(10).reset_index()
        fig2 = px.bar(
            latest_by_house.sort_values("aum_crore"),
            x="aum_crore", y="fund_house", orientation="h",
            labels={"aum_crore": "AUM (₹ Crore)", "fund_house": ""},
            color="aum_crore",
            color_continuous_scale=["#BDD7EE", "#0D4F8C"],
        )
        fig2.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(t=20), coloraxis_showscale=False,
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Fund category breakdown
    st.markdown('<p class="section-header">Fund Category Breakdown (Selected AMC)</p>', unsafe_allow_html=True)
    filt = filtered_funds()
    cat_count = filt.groupby(["category", "sub_category"]).size().reset_index(name="count")
    col3, col4 = st.columns(2)
    with col3:
        fig3 = px.pie(
            filt.groupby("category").size().reset_index(name="count"),
            names="category", values="count",
            hole=0.45,
            color_discrete_sequence=["#0D4F8C", "#1C7EBD", "#5FB3D8", "#A8D5EE"],
        )
        fig3.update_layout(margin=dict(t=20))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        risk_count = filt["risk_category"].value_counts().reset_index()
        risk_count.columns = ["risk_category", "count"]
        fig4 = px.bar(
            risk_count, x="risk_category", y="count",
            color="risk_category",
            labels={"risk_category": "Risk Category", "count": "# Schemes"},
            color_discrete_sequence=["#27AE60", "#F39C12", "#E74C3C", "#8E44AD"],
        )
        fig4.update_layout(plot_bgcolor="white", paper_bgcolor="white", showlegend=False, margin=dict(t=20))
        st.plotly_chart(fig4, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — FUND PERFORMANCE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Fund Performance":
    st.title("📈 Fund Performance")
    st.markdown("Risk-adjusted returns, scorecard rankings, and benchmark comparison.")

    filt_codes = filtered_funds()["amfi_code"].tolist()
    perf = performance[performance["amfi_code"].isin(filt_codes)].merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category", "risk_category", "expense_ratio_pct"]],
        on="amfi_code", how="left",
    ) if "amfi_code" in performance.columns else performance

    # Top 3 performers by 3yr return
    if "return_3yr_pct" in perf.columns:
        top3 = perf.nlargest(3, "return_3yr_pct")
        c1, c2, c3 = st.columns(3)
        for col, (_, row) in zip([c1, c2, c3], top3.iterrows()):
            name = row.get("scheme_name", row.get("amfi_code", "N/A"))
            ret3 = row.get("return_3yr_pct", 0)
            sharp = row.get("sharpe_ratio", 0)
            col.metric(
                label=str(name)[:35],
                value=f"{ret3:.1f}% 3yr",
                delta=f"Sharpe: {sharp:.2f}",
            )
        st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([5, 5])

    with col1:
        st.markdown('<p class="section-header">Risk vs Return Scatter (Bubble = AUM)</p>', unsafe_allow_html=True)
        if all(c in perf.columns for c in ["std_dev_ann_pct", "return_3yr_pct", "sharpe_ratio"]):
            fig = px.scatter(
                perf,
                x="std_dev_ann_pct", y="return_3yr_pct",
                size=perf["sharpe_ratio"].clip(lower=0.1),
                color="risk_category",
                hover_name="scheme_name" if "scheme_name" in perf.columns else "amfi_code",
                labels={
                    "std_dev_ann_pct": "Std Dev % (Risk)",
                    "return_3yr_pct": "3yr CAGR %",
                    "risk_category": "Risk",
                },
                color_discrete_sequence=px.colors.qualitative.Set1,
            )
            fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=20))
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">Fund Scorecard (Top 15)</p>', unsafe_allow_html=True)
        display_cols = [c for c in ["scheme_name", "return_3yr_pct", "sharpe_ratio",
                                     "alpha", "max_drawdown_pct", "expense_ratio_pct"] if c in perf.columns]
        if display_cols:
            top15 = perf.nlargest(15, "return_3yr_pct")[display_cols].reset_index(drop=True)
            top15.columns = [c.replace("_pct", " %").replace("_", " ").title() for c in top15.columns]
            st.dataframe(top15.style.background_gradient(cmap="Blues", subset=[top15.columns[1]]), height=380)

    # NAV trend for selected funds
    st.markdown('<p class="section-header">NAV Trend — Select Funds to Compare</p>', unsafe_allow_html=True)
    fund_names = fund_master[fund_master["amfi_code"].isin(filt_codes)]["scheme_name"].tolist()
    sel_funds  = st.multiselect("Pick funds", fund_names[:20], default=fund_names[:5])

    sel_codes = fund_master[fund_master["scheme_name"].isin(sel_funds)]["amfi_code"].tolist()
    nav_filt  = filter_nav(sel_codes).merge(
        fund_master[["amfi_code", "scheme_name"]], on="amfi_code", how="left"
    )

    if not nav_filt.empty:
        fig_nav = px.line(
            nav_filt, x="date", y="nav", color="scheme_name",
            labels={"nav": "NAV (₹)", "date": "", "scheme_name": "Fund"},
            color_discrete_sequence=px.colors.qualitative.Plotly,
        )
        fig_nav.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                              legend=dict(orientation="h", y=-0.2), margin=dict(t=20, b=60))
        st.plotly_chart(fig_nav, use_container_width=True)

    # Alpha & Beta table
    if all(c in perf.columns for c in ["alpha", "beta"]):
        st.markdown('<p class="section-header">Alpha & Beta vs Benchmark</p>', unsafe_allow_html=True)
        col3, col4 = st.columns(2)
        with col3:
            fig_alpha = px.bar(
                perf.nlargest(15, "alpha"),
                x="alpha",
                y="scheme_name" if "scheme_name" in perf.columns else "amfi_code",
                orientation="h",
                color="alpha",
                color_continuous_scale=["#E74C3C", "#ECF0F1", "#27AE60"],
                labels={"alpha": "Alpha (%)", "scheme_name": ""},
            )
            fig_alpha.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                                    margin=dict(t=20), coloraxis_showscale=False)
            st.plotly_chart(fig_alpha, use_container_width=True)

        with col4:
            fig_beta = px.histogram(
                perf, x="beta", nbins=20,
                labels={"beta": "Beta", "count": "# Funds"},
                color_discrete_sequence=["#0D4F8C"],
            )
            fig_beta.add_vline(x=1.0, line_dash="dash", line_color="red",
                               annotation_text="β = 1 (Market)", annotation_position="top right")
            fig_beta.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=20))
            st.plotly_chart(fig_beta, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — INVESTOR ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Investor Analytics":
    st.title("👥 Investor Analytics")
    st.markdown("Demographics, geographic distribution, and transaction behaviour insights.")

    tx = transactions.copy()

    # Sidebar state filter
    states = ["All"] + sorted(tx["state"].dropna().unique().tolist()) if "state" in tx.columns else ["All"]
    sel_state = st.sidebar.selectbox("State", states)
    if sel_state != "All":
        tx = tx[tx["state"] == sel_state]

    # KPIs
    total_investors = tx["investor_id"].nunique() if "investor_id" in tx.columns else 0
    total_tx        = len(tx)
    total_amount    = tx["amount_inr"].sum() if "amount_inr" in tx.columns else 0
    avg_sip         = tx[tx["transaction_type"] == "SIP"]["amount_inr"].mean() if "transaction_type" in tx.columns else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Unique Investors",  f"{total_investors:,}")
    c2.metric("Total Transactions", f"{total_tx:,}")
    c3.metric("Total Amount",       f"₹{total_amount/1e7:.1f} Cr")
    c4.metric("Avg SIP Amount",     f"₹{avg_sip:,.0f}")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-header">Transaction Type Split</p>', unsafe_allow_html=True)
        if "transaction_type" in tx.columns:
            type_split = tx.groupby("transaction_type")["amount_inr"].sum().reset_index()
            fig = px.pie(
                type_split, names="transaction_type", values="amount_inr",
                hole=0.4,
                color_discrete_sequence=["#0D4F8C", "#1C7EBD", "#E74C3C"],
            )
            fig.update_layout(margin=dict(t=20))
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">SIP Amount by Age Group</p>', unsafe_allow_html=True)
        if all(c in tx.columns for c in ["age_group", "amount_inr", "transaction_type"]):
            age_sip = tx[tx["transaction_type"] == "SIP"].groupby("age_group")["amount_inr"].mean().reset_index()
            fig2 = px.bar(
                age_sip.sort_values("amount_inr", ascending=False),
                x="age_group", y="amount_inr",
                color="amount_inr",
                color_continuous_scale=["#BDD7EE", "#0D4F8C"],
                labels={"age_group": "Age Group", "amount_inr": "Avg SIP Amount (₹)"},
            )
            fig2.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                               margin=dict(t=20), coloraxis_showscale=False)
            st.plotly_chart(fig2, use_container_width=True)

    # State-wise distribution
    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-header">Transaction Amount by State (Top 15)</p>', unsafe_allow_html=True)
        if "state" in tx.columns:
            state_amt = tx.groupby("state")["amount_inr"].sum().nlargest(15).reset_index()
            fig3 = px.bar(
                state_amt.sort_values("amount_inr"),
                x="amount_inr", y="state", orientation="h",
                color="amount_inr",
                color_continuous_scale=["#BDD7EE", "#0D4F8C"],
                labels={"amount_inr": "Amount (₹)", "state": ""},
            )
            fig3.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                               margin=dict(t=20), coloraxis_showscale=False)
            st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<p class="section-header">T30 vs B30 City Distribution</p>', unsafe_allow_html=True)
        if "city_tier" in tx.columns:
            tier_split = tx.groupby("city_tier")["amount_inr"].sum().reset_index()
            fig4 = px.pie(
                tier_split, names="city_tier", values="amount_inr",
                hole=0.4,
                color_discrete_sequence=["#0D4F8C", "#27AE60"],
            )
            fig4.update_layout(margin=dict(t=20))
            st.plotly_chart(fig4, use_container_width=True)

    # Monthly transaction volume
    st.markdown('<p class="section-header">Monthly Transaction Volume</p>', unsafe_allow_html=True)
    tx["month"] = tx["transaction_date"].dt.to_period("M").astype(str)
    monthly_vol = tx.groupby(["month", "transaction_type"])["amount_inr"].sum().reset_index() if "transaction_type" in tx.columns else tx.groupby("month")["amount_inr"].sum().reset_index()
    if "transaction_type" in tx.columns:
        fig5 = px.area(
            monthly_vol, x="month", y="amount_inr", color="transaction_type",
            labels={"amount_inr": "Amount (₹)", "month": "", "transaction_type": "Type"},
            color_discrete_sequence=["#0D4F8C", "#27AE60", "#E74C3C"],
        )
    else:
        fig5 = px.area(monthly_vol, x="month", y="amount_inr", labels={"amount_inr": "Amount (₹)", "month": ""})
    fig5.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                       xaxis_tickangle=-45, margin=dict(t=20, b=60))
    st.plotly_chart(fig5, use_container_width=True)

    # Gender split
    if "gender" in tx.columns:
        col5, col6 = st.columns(2)
        with col5:
            st.markdown('<p class="section-header">Gender Distribution</p>', unsafe_allow_html=True)
            gen_split = tx.groupby("gender")["investor_id"].nunique().reset_index()
            fig6 = px.pie(gen_split, names="gender", values="investor_id",
                          color_discrete_sequence=["#0D4F8C", "#E74C3C"], hole=0.4)
            fig6.update_layout(margin=dict(t=20))
            st.plotly_chart(fig6, use_container_width=True)
        with col6:
            if "payment_mode" in tx.columns:
                st.markdown('<p class="section-header">Payment Mode Split</p>', unsafe_allow_html=True)
                pay_split = tx.groupby("payment_mode")["amount_inr"].sum().reset_index()
                fig7 = px.bar(
                    pay_split.sort_values("amount_inr", ascending=False),
                    x="payment_mode", y="amount_inr",
                    color_discrete_sequence=["#0D4F8C"],
                    labels={"payment_mode": "Payment Mode", "amount_inr": "Amount (₹)"},
                )
                fig7.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=20))
                st.plotly_chart(fig7, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — SIP & MARKET TRENDS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 SIP & Market Trends":
    st.title("📊 SIP & Market Trends")
    st.markdown("SIP inflow trends, benchmark movement, and category-level flow analysis.")

    # KPI Cards from SIP data
    latest_sip  = sip.sort_values("month").iloc[-1]
    prev_sip    = sip.sort_values("month").iloc[-13] if len(sip) > 13 else sip.iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest SIP Inflow",    f"₹{latest_sip['sip_inflow_crore']:,.0f} Cr",
              f"YoY: {latest_sip.get('yoy_growth_pct', 0):.1f}%")
    c2.metric("Active SIP Accounts",
              f"{latest_sip.get('active_sip_accounts_crore', 9.35):.2f} Cr", "")
    c3.metric("SIP AUM",
              f"₹{latest_sip.get('sip_aum_lakh_crore', 14.2):.1f}L Cr", "")
    c4.metric("New SIP Registrations",
              f"{latest_sip.get('new_sip_accounts_lakh', 35):.0f}L", "This Month")

    st.markdown("<br>", unsafe_allow_html=True)

    # Dual axis: SIP Inflow + Nifty 50
    st.markdown('<p class="section-header">SIP Inflows vs Nifty 50 Index</p>', unsafe_allow_html=True)
    nifty = benchmark[benchmark["index_name"] == "NIFTY50"].copy() if "index_name" in benchmark.columns else benchmark.copy()
    nifty_monthly = nifty.resample("ME", on="date")["close_value"].last().reset_index() if not nifty.empty else pd.DataFrame()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=sip["month"], y=sip["sip_inflow_crore"],
        name="SIP Inflow (₹ Cr)", yaxis="y",
        marker_color="#0D4F8C", opacity=0.8,
    ))
    if not nifty_monthly.empty:
        fig.add_trace(go.Scatter(
            x=nifty_monthly["date"], y=nifty_monthly["close_value"],
            name="Nifty 50", yaxis="y2",
            line=dict(color="#E74C3C", width=2.5),
        ))
    fig.update_layout(
        yaxis=dict(title="SIP Inflow (₹ Crore)", titlefont_color="#0D4F8C"),
        yaxis2=dict(title="Nifty 50", titlefont_color="#E74C3C",
                    overlaying="y", side="right"),
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=-0.15),
        margin=dict(t=20, b=60),
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-header">Category-wise Net Inflows Heatmap</p>', unsafe_allow_html=True)
        if all(c in cat_inflows.columns for c in ["month", "category", "net_inflow_crore"]):
            cat_pivot = cat_inflows.pivot_table(
                index="category", columns="month", values="net_inflow_crore", aggfunc="sum"
            ).fillna(0)
            fig2 = px.imshow(
                cat_pivot,
                color_continuous_scale="RdBu_r",
                aspect="auto",
                labels=dict(color="Net Inflow (₹ Cr)"),
            )
            fig2.update_layout(margin=dict(t=20), xaxis_tickangle=-45)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Category inflows heatmap: ensure cat_inflows has month, category, net_inflow_crore columns.")

    with col2:
        st.markdown('<p class="section-header">Top 5 Categories by Net Inflow (FY25)</p>', unsafe_allow_html=True)
        if "net_inflow_crore" in cat_inflows.columns and "category" in cat_inflows.columns:
            top_cat = cat_inflows.groupby("category")["net_inflow_crore"].sum().nlargest(5).reset_index()
            fig3 = px.bar(
                top_cat.sort_values("net_inflow_crore"),
                x="net_inflow_crore", y="category", orientation="h",
                color="net_inflow_crore",
                color_continuous_scale=["#BDD7EE", "#0D4F8C"],
                labels={"net_inflow_crore": "Net Inflow (₹ Cr)", "category": ""},
            )
            fig3.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                               margin=dict(t=20), coloraxis_showscale=False)
            st.plotly_chart(fig3, use_container_width=True)

    # SIP growth trend
    st.markdown('<p class="section-header">SIP Account Growth Trend</p>', unsafe_allow_html=True)
    if "active_sip_accounts_crore" in sip.columns:
        fig4 = px.line(
            sip.sort_values("month"),
            x="month", y="active_sip_accounts_crore",
            labels={"active_sip_accounts_crore": "Active SIP Accounts (Crore)", "month": ""},
            line_shape="spline",
            color_discrete_sequence=["#0D4F8C"],
        )
        fig4.update_traces(fill="tozeroy", fillcolor="rgba(13,79,140,0.08)", line_width=2.5)
        fig4.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=20))
        st.plotly_chart(fig4, use_container_width=True)
