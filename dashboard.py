import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os


DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",
    "database": "sari_sari_store",
}

os.makedirs("output/charts", exist_ok=True)



def query(sql):
    conn = mysql.connector.connect(**DB_CONFIG)
    df = pd.read_sql(sql, conn)
    conn.close()
    return df




# 1. Monthly revenue trend
df_monthly = query("""
    SELECT
        DATE_FORMAT(t.transaction_date, '%Y-%m') AS month,
        SUM(ti.subtotal)                          AS revenue
    FROM transactions t
    JOIN transaction_items ti ON t.transaction_id = ti.transaction_id
    GROUP BY month
    ORDER BY month;
""")
df_monthly["month_label"] = pd.to_datetime(df_monthly["month"]).dt.strftime("%b")

# 2. Top 10 products by revenue
df_top_products = query("""
    SELECT p.product_name, p.category, SUM(ti.subtotal) AS revenue
    FROM transaction_items ti
    JOIN products p ON ti.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category
    ORDER BY revenue DESC
    LIMIT 10;
""")

# 3. Revenue by category (pie)
df_category = query("""
    SELECT p.category, SUM(ti.subtotal) AS revenue
    FROM transaction_items ti
    JOIN products p ON ti.product_id = p.product_id
    GROUP BY p.category
    ORDER BY revenue DESC;
""")

# 4. Sales by day of the week
df_dow = query("""
    SELECT
        DAYNAME(t.transaction_date)                  AS day_name,
        DAYOFWEEK(t.transaction_date)                AS day_num,
        ROUND(AVG(daily.rev), 2)                     AS avg_daily_revenue
    FROM transactions t
    JOIN (
        SELECT transaction_date, SUM(ti.subtotal) AS rev
        FROM transactions t2
        JOIN transaction_items ti ON t2.transaction_id = ti.transaction_id
        GROUP BY transaction_date
    ) daily ON t.transaction_date = daily.transaction_date
    GROUP BY day_name, day_num
    ORDER BY day_num;
""")

dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
df_dow["day_name"] = pd.Categorical(df_dow["day_name"], categories=dow_order, ordered=True)
df_dow = df_dow.sort_values("day_name")


# ── Build 2×2 dashboard ───────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
fig, axes = plt.subplots(2, 2, figsize=(16, 11))
fig.suptitle("Sari-Sari Store Sales Dashboard — 2026", fontsize=18, fontweight="bold", y=0.98)

PESO = "₱"
category_colors = {
    "Beverages":      "#4C9BE8",
    "Snacks":         "#F4845F",
    "Canned Goods":   "#56A98E",
    "Condiments":     "#F2C94C",
    "Personal Care":  "#BB6BD9",
    "Instant Noodles":"#EB5757",
    "Staples":        "#6FCF97",
}

# ── Chart 1: Monthly Revenue Trend (line) ────────────────────
ax1 = axes[0, 0]
ax1.plot(df_monthly["month_label"], df_monthly["revenue"],
         marker="o", linewidth=2.5, color="#4C9BE8", markersize=7, markerfacecolor="white", markeredgewidth=2)
ax1.fill_between(df_monthly["month_label"], df_monthly["revenue"],
                 alpha=0.12, color="#4C9BE8")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{PESO}{x/1000:.0f}K"))
ax1.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold", pad=10)
ax1.set_xlabel("Month")
ax1.set_ylabel("Revenue")
ax1.tick_params(axis="x", labelsize=9)
# Annotate peak month
peak_idx = df_monthly["revenue"].idxmax()
ax1.annotate(f"Peak\n{PESO}{df_monthly.loc[peak_idx,'revenue']:,.0f}",
             xy=(df_monthly.loc[peak_idx,"month_label"], df_monthly.loc[peak_idx,"revenue"]),
             xytext=(0, 18), textcoords="offset points",
             ha="center", fontsize=8, color="#185FA5",
             arrowprops=dict(arrowstyle="->", color="#185FA5", lw=1.2))

# ── Chart 2: Top 10 Products by Revenue (horizontal bar) ─────
ax2 = axes[0, 1]
colors_top = [category_colors.get(c, "#888") for c in df_top_products["category"]]
bars = ax2.barh(df_top_products["product_name"], df_top_products["revenue"],
                color=colors_top, edgecolor="none", height=0.65)
ax2.set_title("Top 10 Products by Revenue", fontsize=13, fontweight="bold", pad=10)
ax2.set_xlabel("Revenue")
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{PESO}{x:,.0f}"))
ax2.invert_yaxis()
ax2.tick_params(axis="y", labelsize=9)
for bar in bars:
    ax2.text(bar.get_width() + 200, bar.get_y() + bar.get_height()/2,
             f"{PESO}{bar.get_width():,.0f}", va="center", fontsize=8, color="#444")

# ── Chart 3: Revenue by Category (donut) ─────────────────────
ax3 = axes[1, 0]
pie_colors = [category_colors.get(c, "#888") for c in df_category["category"]]
wedges, texts, autotexts = ax3.pie(
    df_category["revenue"],
    labels=df_category["category"],
    autopct="%1.1f%%",
    startangle=140,
    colors=pie_colors,
    pctdistance=0.82,
    wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),
)
for t in texts:    t.set_fontsize(9)
for at in autotexts: at.set_fontsize(8); at.set_fontweight("bold")
ax3.set_title("Revenue Share by Category", fontsize=13, fontweight="bold", pad=10)
total_rev = df_category["revenue"].sum()
ax3.text(0, 0, f"{PESO}{total_rev/1000:.1f}K\ntotal",
         ha="center", va="center", fontsize=11, fontweight="bold", color="#333")

# ── Chart 4: Average Daily Revenue by Day of Week (bar) ──────
ax4 = axes[1, 1]
bar_colors = ["#F4845F" if d in ("Saturday","Sunday") else "#4C9BE8"
              for d in df_dow["day_name"]]
ax4.bar(df_dow["day_name"], df_dow["avg_daily_revenue"],
        color=bar_colors, edgecolor="none", width=0.6)
ax4.set_title("Avg. Daily Revenue by Day of Week", fontsize=13, fontweight="bold", pad=10)
ax4.set_xlabel("Day")
ax4.set_ylabel("Avg. Revenue")
ax4.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{PESO}{x:,.0f}"))
ax4.tick_params(axis="x", labelrotation=30, labelsize=9)

# Highlight weekend bars
from matplotlib.patches import Patch
legend_items = [Patch(color="#4C9BE8", label="Weekday"),
                Patch(color="#F4845F", label="Weekend")]
ax4.legend(handles=legend_items, fontsize=9, loc="lower right")

# ── Final layout & save ───────────────────────────────────────
plt.tight_layout(rect=[0, 0, 1, 0.97])
output_path = "output/charts/sales_dashboard.png"
plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white")
plt.show()
print(f"\nDashboard saved to {output_path}")


# ── Print key insights to terminal ───────────────────────────
print("\n── KEY INSIGHTS ──────────────────────────────────────")
print(f"Total annual revenue:  {PESO}{total_rev:,.2f}")
print(f"Best month:            {df_monthly.loc[peak_idx,'month_label']} "
      f"({PESO}{df_monthly.loc[peak_idx,'revenue']:,.2f})")
print(f"Top product:           {df_top_products.iloc[0]['product_name']} "
      f"({PESO}{df_top_products.iloc[0]['revenue']:,.2f})")
print(f"Top category:          {df_category.iloc[0]['category']} "
      f"({df_category.iloc[0]['revenue']/total_rev*100:.1f}% of revenue)")
best_day = df_dow.loc[df_dow['avg_daily_revenue'].idxmax()]
print(f"Best day of week:      {best_day['day_name']} "
      f"(avg {PESO}{best_day['avg_daily_revenue']:,.2f}/day)")