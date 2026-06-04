from sqlalchemy import create_engine
import pandas as pd

engine = create_engine("sqlite:///data/db/bluestock_mf.db")

fund_master = pd.read_csv("data/raw/01_fund_master.csv")
nav = pd.read_csv("data/processed/clean_nav_history.csv")
transactions = pd.read_csv("data/processed/clean_transactions.csv")
performance = pd.read_csv("data/processed/clean_performance.csv")
aum = pd.read_csv("data/raw/03_aum_by_fund_house.csv")

fund_master.to_sql("dim_fund", engine, if_exists="replace", index=False)
nav.to_sql("fact_nav", engine, if_exists="replace", index=False)
transactions.to_sql("fact_transactions", engine, if_exists="replace", index=False)
performance.to_sql("fact_performance", engine, if_exists="replace", index=False)
aum.to_sql("fact_aum", engine, if_exists="replace", index=False)

print("Data loaded successfully")

print(pd.read_sql("select count(*) from dim_fund", engine))
print(pd.read_sql("select count(*) from fact_nav", engine))
print(pd.read_sql("select count(*) from fact_transactions", engine))
print(pd.read_sql("select count(*) from fact_performance", engine))


