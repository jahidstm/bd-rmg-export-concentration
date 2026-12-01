# Load the four clean tables into PostgreSQL. The password comes from pgpass.conf, not from this file.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/rmg_export_db")

with engine.begin() as conn:
    conn.exec_driver_sql((ROOT / "sql" / "00_schema.sql").read_text())
    for name in ["rmg_vs_total", "woven_knit", "products", "markets"]:
        df = pd.read_csv(ROOT / "data" / "processed" / f"clean_{name}.csv")
        df.to_sql(name, conn, if_exists="append", index=False)
        rows = conn.execute(text(f"SELECT COUNT(*) FROM {name}")).scalar()
        assert rows == len(df)
        print(f"{name}: {rows} rows")
