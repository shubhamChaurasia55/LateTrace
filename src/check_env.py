import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

REQUIRED_FILES = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_order_reviews_dataset.csv",
]


def main():
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise SystemExit("ERROR: DATABASE_URL is missing in .env")

    # 1. Check PostgreSQL connection
    engine = create_engine(db_url)
    with engine.connect() as conn:
        db_name = conn.execute(text("SELECT current_database();")).scalar()
    print(f"DB connected: {db_name}")

    # 2. Check all 5 raw CSV files exist
    raw_dir = Path("data/raw")
    missing = [f for f in REQUIRED_FILES if not (raw_dir / f).exists()]

    if missing:
        print("Missing CSV files:")
        for f in missing:
            print(f"  - {f}")
    else:
        print("CSV check: OK (all 5 files found)")


if __name__ == "__main__":
    main()
