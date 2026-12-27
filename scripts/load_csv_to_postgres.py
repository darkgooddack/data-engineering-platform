
import os
from pathlib import Path

import psycopg2
from psycopg2 import sql


DATA_DIR = Path("/opt/airflow/data/olist")

TABLES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


def main():
    connection = psycopg2.connect(
        host=os.getenv("POSTGRES__HOST", "postgres"),
        port=os.getenv("POSTGRES__PORT", "5432"),
        dbname=os.getenv("POSTGRES__DATABASE", "olist"),
        user=os.getenv("POSTGRES__USER", "olist"),
        password=os.getenv("POSTGRES__PASSWORD"),
    )

    try:
        with connection:
            with connection.cursor() as cursor:
                for table, filename in TABLES.items():
                    file_path = DATA_DIR / filename

                    if not file_path.exists():
                        raise FileNotFoundError(file_path)

                    print(f"Loading {filename} into {table}...")

                    copy_query = sql.SQL(
                        """
                        COPY {} FROM STDIN
                        WITH (FORMAT CSV, HEADER TRUE, NULL '')
                        """
                    ).format(sql.Identifier(table))

                    with file_path.open("r", encoding="utf-8", newline="") as csv_file:
                        cursor.copy_expert(
                            copy_query.as_string(connection),
                            csv_file,
                        )

                    cursor.execute(
                        sql.SQL("SELECT COUNT(*) FROM {}").format(
                            sql.Identifier(table)
                        )
                    )

                    row_count = cursor.fetchone()[0]
                    print(f"{table}: {row_count} rows loaded")

        print("All CSV files loaded successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
