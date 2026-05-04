import mysql.connector
import pandas as pd
import numpy as np

# ── Update these to match your MySQL setup ─────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",          # ← put your MySQL password here
    "database": "sari_sari_store",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def to_python(value):
    """Convert numpy scalar types to native Python so mysql-connector accepts them."""
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def load_table(conn, csv_path, table_name, columns):
    """Load a CSV into a MySQL table, safely casting all numpy types."""
    df = pd.read_csv(csv_path)
    cursor = conn.cursor()

    placeholders = ", ".join(["%s"] * len(columns))
    col_names    = ", ".join(columns)
    sql = f"INSERT IGNORE INTO {table_name} ({col_names}) VALUES ({placeholders})"

    # Convert every value to a native Python type
    rows = [
        tuple(to_python(row[c]) for c in columns)
        for _, row in df.iterrows()
    ]

    cursor.executemany(sql, rows)
    conn.commit()
    print(f"  Loaded {len(rows)} rows → {table_name}")
    cursor.close()


def main():
    print("Connecting to MySQL...")
    conn = get_connection()
    print("Connected!\n")

    print("Loading tables...")
    load_table(conn, "data/raw/products.csv",          "products",
               ["product_id", "product_name", "category", "unit_price", "unit"])

    load_table(conn, "data/raw/customers.csv",         "customers",
               ["customer_id", "customer_name", "is_regular"])

    load_table(conn, "data/raw/transactions.csv",      "transactions",
               ["transaction_id", "transaction_date", "transaction_time",
                "customer_id", "payment_method"])

    load_table(conn, "data/raw/transaction_items.csv", "transaction_items",
               ["item_id", "transaction_id", "product_id", "quantity", "unit_price"])

    conn.close()
    print("\nAll data loaded successfully into MySQL!")


if __name__ == "__main__":
    main()