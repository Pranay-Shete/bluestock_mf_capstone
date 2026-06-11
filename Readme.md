# Bluestock Fintech — Mutual Fund Analytics Platform

**Capstone Project | Data Analyst Intern | June 2026**

An end-to-end Mutual Fund Analytics Platform built using Python, SQL, and interactive dashboards — covering data ingestion from AMFI India, ETL pipeline design, exploratory data analysis, risk-adjusted performance metrics, and investor behaviour insights.

---

## Project Structure

```
bluestock_mf_capstone/
├── data/
│   ├── raw/                  ← 10 original CSV datasets (AMFI sourced)
│   ├── processed/            ← Cleaned CSVs + computed metrics
│   └── db/
│       └── bluestock_mf.db   ← SQLite database (star schema)
│
├── notebooks/
│   ├── 01_data_ingestion.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda_analysis.ipynb
│   ├── 04_performance_analytics.ipynb
│   └── 05_advanced_analytics.ipynb
│
├── scripts/
│   ├── data_ingestion.py     ← Load all CSVs, print shape/dtypes
│   ├── live_nav_fetch.py     ← Fetch live NAV from mfapi.in
│   ├── load_to_sqlite.py     ← ETL: CSVs → SQLite star schema
│   └── recommender.py        ← Fund recommendation engine
│
├── dashboard/
│   └── streamlit_app.py      ← Interactive Streamlit dashboard (Day 5)
│
├── sql/
│   ├── schema.sql            ← CREATE TABLE statements
│   └── queries.sql           ← 10 analytical SQL queries
│
├── reports/
│   ├── Final_Report.pdf
│   └── Presentation.pptx
│
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Clone the Repo

```bash
git clone https://github.com/Pranay-Shete/bluestock-mf-capstone.git
cd bluestock-mf-capstone
```

### 2. Create Environment & Install Dependencies

```bash
conda create -n bluestock python=3.11 -y
conda activate bluestock
pip install -r requirements.txt
```

### 3. Run the ETL Pipeline

```bash
# Step 1: Ingest raw CSVs
python scripts/data_ingestion.py

# Step 2: Fetch live NAV from mfapi.in (requires internet)
python scripts/live_nav_fetch.py

# Step 3: Load cleaned data into SQLite
python scripts/load_to_sqlite.py
```

### 4. Launch the Dashboard

```bash
streamlit run dashboard/streamlit_app.py
```

Opens at `http://localhost:8501` with 4 pages:
- Industry Overview
- Fund Performance
- Investor Analytics
- SIP & Market Trends

### 5. Run Fund Recommender

```bash
python scripts/recommender.py --risk Moderate --top 3
python scripts/recommender.py --all
```

---

## Datasets

| File | Rows | Description |
|------|------|-------------|
| `01_fund_master.csv` | 40 | Master list of 40 AMFI-registered schemes |
| `02_nav_history.csv` | ~46,000 | Daily NAV Jan 2022–May 2026 |
| `03_aum_by_fund_house.csv` | ~90 | Quarterly AUM for 10 fund houses |
| `04_monthly_sip_inflows.csv` | 48 | Monthly SIP inflows (AMFI Monthly Notes) |
| `05_category_inflows.csv` | ~144 | Net inflows by fund category FY25 |
| `06_industry_folio_count.csv` | 21 | Total folio count growth milestones |
| `07_scheme_performance.csv` | 40 | 1yr/3yr/5yr returns, Sharpe, Alpha, Beta |
| `08_investor_transactions.csv` | ~32,000 | SIP + Lumpsum + Redemption transactions |
| `09_portfolio_holdings.csv` | ~320 | Top equity holdings per fund (Dec 2025) |
| `10_benchmark_indices.csv` | ~8,000 | Nifty 50, Nifty 100, BSE SmallCap daily values |

All data is sourced from **AMFI India**, **mfapi.in**, and **NSE/BSE** public data. For educational purposes only.

---

## Key Results

| Metric | Value |
|--------|-------|
| Industry AUM (Dec 2025) | ₹81 lakh crore |
| SIP Inflow (Dec 2025) | ₹31,002 crore (all-time high) |
| Active SIP Accounts | 9.35 crore |
| Best 3yr CAGR (large cap) | ~18.4% |
| Highest Sharpe Ratio | ~1.82 (HDFC Top 100 Direct) |
| Funds with positive Alpha | 28 out of 40 (70%) |
| At-risk SIP investors | ~18% (avg gap > 35 days) |

---

## Performance Metrics Computed

- **CAGR** — 1yr, 3yr, 5yr compound annual growth rate
- **Sharpe Ratio** — `(Rp - Rf) / σp × √252` (Rf = 6.5%)
- **Sortino Ratio** — penalises only downside volatility
- **Alpha & Beta** — OLS regression vs Nifty 100
- **Max Drawdown** — worst peak-to-trough NAV decline
- **VaR (95%)** — 5th percentile of daily return distribution
- **CVaR (95%)** — mean of returns beyond VaR threshold
- **Sector HHI** — portfolio concentration index per fund

---

## Technologies Used

| Category | Tool |
|----------|------|
| Language | Python 3.11 |
| Data Processing | Pandas, NumPy |
| Visualisation | Matplotlib, Seaborn, Plotly |
| Database | SQLite + SQLAlchemy |
| Statistics | SciPy (OLS regression) |
| Dashboard | Streamlit |
| Notebooks | JupyterLab |
| Version Control | Git + GitHub |
| API | mfapi.in (NAV data) |

---

## Submission Checklist

- [x] D1 — ETL Pipeline (`data_ingestion.py`, `live_nav_fetch.py`, `load_to_sqlite.py`)
- [x] D2 — SQLite Database (`bluestock_mf.db`, `schema.sql`, `queries.sql`)
- [x] D3 — EDA Notebook (`03_eda_analysis.ipynb`, 15+ charts)
- [x] D4 — Performance Metrics (`04_performance_analytics.ipynb`, `fund_scorecard.csv`)
- [x] D5 — Interactive Dashboard (`streamlit_app.py` — 4 pages, slicers, KPIs)
- [x] D6 — Advanced Analytics (`05_advanced_analytics.ipynb`, VaR, cohort, HHI)
- [x] D7 — Final Report + Slides (`Final_Report.pdf`, `Presentation.pptx`)
- [x] Bonus — Streamlit Web App as Power BI alternative (+10 marks)

---

## Data Disclaimer

All AMFI codes, NAV values, AUM figures, and SIP data are sourced from publicly available AMFI India data and mfapi.in. Investor transaction data is synthetically generated using real demographic distributions. **This project is for educational purposes only and does not constitute financial advice.**

---

**Author:** Pranay Shete | B.E. Computer Science, Sipna College, Amravati (2025)  
**LinkedIn:** [linkedin.com/in/pranay-shete-0755b0224](https://linkedin.com/in/pranay-shete-0755b0224)  
**GitHub:** [github.com/Pranay-Shete](https://github.com/Pranay-Shete)
