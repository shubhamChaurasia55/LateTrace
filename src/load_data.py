import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

RAW_DIR = Path("data/raw")
SCHEMA_PATH = Path("sql/schema.sql")

# Order matters because of foreign key constraints
TABLES = [
    (
        "customers",
        "olist_customers_dataset.csv",
        [],
        {"customer_zip_code_prefix": str},
    ),
    (
        "sellers",
        "olist_sellers_dataset.csv",
        [],
        {"seller_zip_code_prefix": str},
    ),
    (
        "orders",
        "olist_orders_dataset.csv",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
        {},
    ),
    (
        "order_items",
        "olist_order_items_dataset.csv",
        ["shipping_limit_date"],
        {},
    ),
    (
        "order_reviews",
        "olist_order_reviews_dataset.csv",
        ["review_creation_date", "review_answer_timestamp"],
        {},
    ),
]


def run_schema(engine):
    """Recreate all tables cleanly from sql/schema.sql."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with engine.begin() as conn:
        for stmt in schema_sql.split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))
    print("Schema applied cleanly.")


def load_tables(engine):
    """Read each CSV and load it into PostgreSQL."""
    for table_name, filename, date_cols, dtypes in TABLES:
        csv_path = RAW_DIR / filename
        df = pd.read_csv(csv_path, dtype=dtypes)

        # Convert date columns so empty strings become proper SQL NULLs
        for col in date_cols:
            df[col] = pd.to_datetime(df[col], errors="coerce")

        df.to_sql(
            table_name,
            engine,
            if_exists="append",
            index=False,
            chunksize=2000,
            method="multi",
        )
        print(f"Loaded {table_name:<15} -> {len(df):,} rows")


def main():
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise SystemExit("ERROR: DATABASE_URL is missing in .env")

    engine = create_engine(db_url)
    run_schema(engine)
    load_tables(engine)
    print("Done! All 5 tables loaded.")


if __name__ == "__main__":
    main()
