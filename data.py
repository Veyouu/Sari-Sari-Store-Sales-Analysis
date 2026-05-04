import pandas as pd
import numpy as np
import random
from datetime import date, timedelta, time
import os

random.seed(42)
np.random.seed(42)


START_DATE  = date(2024, 1, 1)
END_DATE    = date(2024, 12, 31)
OUTPUT_DIR  = "data/raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)


products = [
    # Beverages
    {"product_id": 1,  "product_name": "Coke 250ml",         "category": "Beverages",    "unit_price": 15.00, "unit": "bottle"},
    {"product_id": 2,  "product_name": "Royal 250ml",         "category": "Beverages",    "unit_price": 15.00, "unit": "bottle"},
    {"product_id": 3,  "product_name": "Sprite 250ml",        "category": "Beverages",    "unit_price": 15.00, "unit": "bottle"},
    {"product_id": 4,  "product_name": "Kopiko 3-in-1",       "category": "Beverages",    "unit_price":  7.00, "unit": "sachet"},
    {"product_id": 5,  "product_name": "Milo Sachet",         "category": "Beverages",    "unit_price":  9.00, "unit": "sachet"},
    {"product_id": 6,  "product_name": "C2 Apple 230ml",      "category": "Beverages",    "unit_price": 18.00, "unit": "bottle"},
    # Snacks
    {"product_id": 7,  "product_name": "Nova Country Cheddar","category": "Snacks",       "unit_price": 12.00, "unit": "pack"},
    {"product_id": 8,  "product_name": "Piattos Cheese",      "category": "Snacks",       "unit_price": 22.00, "unit": "pack"},
    {"product_id": 9,  "product_name": "Boy Bawang",          "category": "Snacks",       "unit_price": 10.00, "unit": "pack"},
    {"product_id": 10, "product_name": "Chicharon ni Mang Juan","category": "Snacks",     "unit_price": 10.00, "unit": "pack"},
    {"product_id": 11, "product_name": "Skyflakes Crackers",  "category": "Snacks",       "unit_price":  8.00, "unit": "pack"},
    # Canned Goods
    {"product_id": 12, "product_name": "Argentina Corned Beef 150g","category": "Canned Goods","unit_price": 42.00,"unit": "can"},
    {"product_id": 13, "product_name": "Spam Lite 340g",      "category": "Canned Goods", "unit_price": 89.00, "unit": "can"},
    {"product_id": 14, "product_name": "555 Sardines Hot",    "category": "Canned Goods", "unit_price": 20.00, "unit": "can"},
    {"product_id": 15, "product_name": "Century Tuna Flakes", "category": "Canned Goods", "unit_price": 22.00, "unit": "can"},
    # Condiments & Cooking
    {"product_id": 16, "product_name": "Datu Puti Soy Sauce 200ml","category": "Condiments","unit_price": 20.00,"unit": "bottle"},
    {"product_id": 17, "product_name": "Silver Swan Vinegar 200ml","category": "Condiments","unit_price": 18.00,"unit": "bottle"},
    {"product_id": 18, "product_name": "Knorr Sinigang Mix",  "category": "Condiments",   "unit_price": 10.00, "unit": "sachet"},
    {"product_id": 19, "product_name": "Magic Sarap 8g",      "category": "Condiments",   "unit_price":  5.00, "unit": "sachet"},
    # Personal Care
    {"product_id": 20, "product_name": "Safeguard Soap 60g",  "category": "Personal Care","unit_price": 22.00, "unit": "piece"},
    {"product_id": 21, "product_name": "Head & Shoulders Sachet","category": "Personal Care","unit_price": 9.00,"unit": "sachet"},
    {"product_id": 22, "product_name": "Colgate 25g",         "category": "Personal Care","unit_price": 18.00, "unit": "piece"},
    # Staples
    {"product_id": 23, "product_name": "Lucky Me Pancit Canton","category": "Instant Noodles","unit_price": 14.00,"unit": "pack"},
    {"product_id": 24, "product_name": "Nissin Cup Noodles",  "category": "Instant Noodles","unit_price": 22.00,"unit": "cup"},
    {"product_id": 25, "product_name": "White King Rice 1kg", "category": "Staples",      "unit_price": 58.00, "unit": "pack"},
]

df_products = pd.DataFrame(products)

# ── Customers ─────────────────────────────────────────────────
customer_names = [
    "Walk-in", "Aling Rosa", "Mang Tonyo", "Ate Nena", "Kuya Boyet",
    "Nanay Caring", "Tatay Romy", "Ate Glenda", "Mang Peping", "Inday Sol"
]
customers = [
    {"customer_id": i+1, "customer_name": name, "is_regular": i > 0}
    for i, name in enumerate(customer_names)
]
df_customers = pd.DataFrame(customers)

# ── Generate transactions ──────────────────────────────────────
# Popularity weights — some products sell much more
product_ids   = [p["product_id"] for p in products]
popularity    = [8,6,5,10,7,4, 9,5,8,6,7, 4,2,9,8, 5,4,7,9, 4,6,4, 12,5,3]

transactions  = []
items         = []
txn_id        = 1
item_id       = 1

current_date  = START_DATE
while current_date <= END_DATE:
    day_of_week = current_date.weekday()  # 0=Mon … 6=Sun
    is_weekend  = day_of_week >= 5
    is_month_end= current_date.day >= 25  # payday bump
    is_holiday  = current_date.month == 12 and current_date.day >= 20  # Christmas season

    # Number of transactions per day
    base_txns = 18
    if is_weekend:   base_txns += 8
    if is_month_end: base_txns += 5
    if is_holiday:   base_txns += 12
    num_txns = max(5, int(np.random.normal(base_txns, 3)))

    for _ in range(num_txns):
        # Random time
        if random.random() < 0.45:
            hour = random.randint(6, 9)
        else:
            hour = random.randint(14, 20)
        minute = random.randint(0, 59)
        txn_time = time(hour, minute)

        customer_id = random.choices(
            [c["customer_id"] for c in customers],
            weights=[5,4,4,3,3,3,3,2,2,2]
        )[0]

        payment = random.choices(
            ["Cash", "GCash", "Utang"],
            weights=[75, 20, 5]
        )[0]

        transactions.append({
            "transaction_id":   txn_id,
            "transaction_date": current_date.strftime("%Y-%m-%d"),
            "transaction_time": txn_time.strftime("%H:%M:%S"),
            "customer_id":      customer_id,
            "payment_method":   payment,
        })

        # 1–4 items per transaction
        num_items = random.choices([1, 2, 3, 4], weights=[40, 35, 18, 7])[0]
        chosen_products = random.choices(product_ids, weights=popularity, k=num_items)
        chosen_products = list(set(chosen_products))  # no duplicate products per txn

        for pid in chosen_products:
            price = next(p["unit_price"] for p in products if p["product_id"] == pid)
            qty   = random.choices([1, 2, 3, 4, 5], weights=[60, 25, 9, 4, 2])[0]
            items.append({
                "item_id":        item_id,
                "transaction_id": txn_id,
                "product_id":     pid,
                "quantity":       qty,
                "unit_price":     price,
            })
            item_id += 1

        txn_id += 1
    current_date += timedelta(days=1)

df_transactions = pd.DataFrame(transactions)
df_items        = pd.DataFrame(items)


df_products.to_csv(f"{OUTPUT_DIR}/products.csv",      index=False)
df_customers.to_csv(f"{OUTPUT_DIR}/customers.csv",    index=False)
df_transactions.to_csv(f"{OUTPUT_DIR}/transactions.csv", index=False)
df_items.to_csv(f"{OUTPUT_DIR}/transaction_items.csv",index=False)

print("Data generation complete!")
print(f"  Products:          {len(df_products):>6,}")
print(f"  Customers:         {len(df_customers):>6,}")
print(f"  Transactions:      {len(df_transactions):>6,}")
print(f"  Transaction items: {len(df_items):>6,}")
print(f"  Total revenue:    ₱{df_items['quantity'].multiply(df_items['unit_price']).sum():>10,.2f}")
print("\nCSV files saved to data/raw/")