import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from pathlib import Path

# -------------------- PAGE SETTINGS --------------------
st.set_page_config(page_title="Retail Sales Analytics", page_icon="📊", layout="wide")
st.title("📊 Retail Sales Analytics Dashboard")
st.caption("A practical business tool for sales, profit and inventory analysis")

DATA_FILE = Path(__file__).with_name("sales_data.csv")
DB_FILE = Path(__file__).with_name("retail_sales.db")

REQUIRED = ["Date", "Product", "Category", "Quantity",
            "Unit_Price", "Unit_Cost", "Stock"]

# -------------------- DATA FUNCTIONS --------------------
def load_sample_data():
    """Read the sample CSV file."""
    return pd.read_csv(DATA_FILE)

def validate_data(data):
    """Check required columns and clean invalid records."""
    missing = [column for column in REQUIRED if column not in data.columns]
    if missing:
        return None, "Missing required columns: " + ", ".join(missing)

    data = data.copy()
    for column in ["Quantity", "Unit_Price", "Unit_Cost", "Stock"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Product"] = data["Product"].astype("string").str.strip()
    data["Category"] = data["Category"].astype("string").str.strip()

    data = data.dropna(subset=REQUIRED)
    data = data[(data["Quantity"] >= 0) &
                (data["Unit_Price"] >= 0) &
                (data["Unit_Cost"] >= 0) &
                (data["Stock"] >= 0)]
    data = data[(data["Product"] != "") & (data["Category"] != "")]
    if data.empty:
        return None, "No valid records were found. Please check your CSV file."
    return data, None

def add_calculations(data):
    """Calculate revenue, cost, profit and margin."""
    data = data.copy()
    data["Revenue"] = data["Quantity"] * data["Unit_Price"]
    data["Total_Cost"] = data["Quantity"] * data["Unit_Cost"]
    data["Profit"] = data["Revenue"] - data["Total_Cost"]
    data["Profit_Margin"] = data.apply(
        lambda row: (row["Profit"] / row["Revenue"] * 100)
        if row["Revenue"] > 0 else 0, axis=1
    )
    return data

def save_to_sql(data):
    """Save processed sales records into a local SQLite database."""
    with sqlite3.connect(DB_FILE) as connection:
        data.to_sql("sales", connection, if_exists="replace", index=False)

# -------------------- DATA INPUT --------------------
with st.sidebar:
    st.header("Data options")
    uploaded = st.file_uploader("Upload a sales CSV file", type=["csv"])
    st.write("If you do not upload a file, the sample data will be used.")
    st.divider()
    st.caption("Low-stock alert threshold: 5 units")

try:
    raw_data = pd.read_csv(uploaded) if uploaded is not None else load_sample_data()
except Exception as error:
    st.error(f"Could not read the CSV file: {error}")
    st.stop()

clean_data, problem = validate_data(raw_data)
if problem:
    st.error(problem)
    st.stop()

data = add_calculations(clean_data)
save_to_sql(data)

# -------------------- FILTERS --------------------
st.sidebar.subheader("Report filters")
categories = sorted(data["Category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Choose categories", categories, default=categories
)
start_date = data["Date"].min().date()
end_date = data["Date"].max().date()
date_range = st.sidebar.date_input("Choose date range", value=(start_date, end_date))

filtered = data[data["Category"].isin(selected_categories)]
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[
        (filtered["Date"].dt.date >= date_range[0]) &
        (filtered["Date"].dt.date <= date_range[1])
    ]

if filtered.empty:
    st.warning("No sales records match these filters. Change the filters to see results.")
    st.stop()

# -------------------- KEY PERFORMANCE INDICATORS --------------------
total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
units_sold = filtered["Quantity"].sum()
margin = (total_profit / total_revenue * 100) if total_revenue else 0

st.subheader("Business overview")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"Rs. {total_revenue:,.0f}")
k2.metric("Total Profit", f"Rs. {total_profit:,.0f}")
k3.metric("Units Sold", f"{units_sold:,.0f}")
k4.metric("Profit Margin", f"{margin:.1f}%")

# -------------------- SALES CHARTS --------------------
left, right = st.columns(2)
with left:
    st.subheader("Revenue by product")
    product_sales = filtered.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    product_sales.plot(kind="bar", ax=ax)
    ax.set_xlabel("Product")
    ax.set_ylabel("Revenue (Rs.)")
    ax.set_title("Product-wise Revenue")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with right:
    st.subheader("Monthly sales trend")
    monthly = filtered.set_index("Date").resample("ME")["Revenue"].sum()
    if monthly.empty:
        st.info("Not enough date information to show a monthly trend.")
    else:
        fig, ax = plt.subplots()
        monthly.plot(kind="line", marker="o", ax=ax)
        ax.set_xlabel("Month")
        ax.set_ylabel("Revenue (Rs.)")
        ax.set_title("Monthly Revenue Trend")
        plt.xticks(rotation=35, ha="right")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# -------------------- PRODUCT MOVEMENT & INVENTORY --------------------
st.subheader("Product movement")
movement = filtered.groupby("Product", as_index=False).agg(
    Units_Sold=("Quantity", "sum"),
    Revenue=("Revenue", "sum"),
    Profit=("Profit", "sum")
).sort_values("Units_Sold", ascending=False)
st.dataframe(movement, use_container_width=True)

st.subheader("Inventory alerts")
inventory = filtered.groupby("Product", as_index=False).agg(
    Current_Stock=("Stock", "min")
)
low_stock = inventory[inventory["Current_Stock"] <= 5]
if low_stock.empty:
    st.success("No low-stock products in the selected records.")
else:
    st.warning("Some products have 5 or fewer units in the sample stock records.")
    st.dataframe(low_stock, use_container_width=True)

# -------------------- SQL DATABASE CHECK --------------------
with sqlite3.connect(DB_FILE) as connection:
    database_preview = pd.read_sql_query(
        "SELECT Product, SUM(Quantity) AS Units_Sold, "
        "SUM(Revenue) AS Revenue, SUM(Profit) AS Profit "
        "FROM sales GROUP BY Product ORDER BY Revenue DESC",
        connection
    )

with st.expander("View SQL database summary"):
    st.write("The cleaned sales data is stored in a local SQLite database.")
    st.dataframe(database_preview, use_container_width=True)

# -------------------- DOWNLOAD REPORT --------------------
st.subheader("Download your report")
csv_report = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇ Download filtered sales report (CSV)",
    data=csv_report,
    file_name="retail_sales_report.csv",
    mime="text/csv"
)

st.caption("Note: This is a learning prototype using sample or uploaded CSV data. "
           "Inventory figures are interpreted from the supplied records; "
           "connect a live stock system for real-time inventory.")
