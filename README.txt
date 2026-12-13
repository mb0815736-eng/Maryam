# Retail Sales Analytics Dashboard

## What this project does
This Python application helps a small retail shop review sales performance. It reads a CSV file, validates records, calculates revenue/profit/margin, displays charts, highlights low-stock records, saves processed data to SQLite, and lets the user download a filtered report.

## Tools used
- Python: main programming language
- pandas: data cleaning, calculations and summaries
- matplotlib: charts
- SQLite: local SQL database
- Streamlit: interactive dashboard interface

## Files
- `app.py` — main application
- `sales_data.csv` — sample dataset
- `requirements.txt` — required Python packages

## Installation (Windows)
1. Install Python 3.10 or later.
2. Open Command Prompt in this project folder.
3. Run: `python -m pip install -r requirements.txt`
   If that does not work, try: `py -m pip install -r requirements.txt`
4. Run: `streamlit run app.py`
5. A browser tab should open. If not, copy the local URL shown in Command Prompt into your browser.
6. Upload `sales_data.csv` in the sidebar, or use the sample data automatically.

## How to use
1. Upload a CSV with these columns: Date, Product, Category, Quantity, Unit_Price, Unit_Cost, Stock.
2. Select categories and a date range in the sidebar.
3. Review revenue, profit, units sold and profit margin.
4. View product revenue and monthly trend charts.
5. Review product movement and low-stock alerts.
6. Open the SQL summary expander to view the SQLite summary.
7. Download the filtered report as CSV.

## Formulas
- Revenue = Quantity × Unit_Price
- Total Cost = Quantity × Unit_Cost
- Profit = Revenue − Total Cost
- Profit Margin (%) = Profit ÷ Revenue × 100

## Testing checklist
- Run with the included sample CSV.
- Change a quantity in the CSV and upload it again; totals should change.
- Set a product's Stock to 2; it should appear in the low-stock alert.
- Remove a required column; the app should show a validation message.
- Change category/date filters and confirm that the summary changes.

## Important limitation
This is a student prototype, not a live point-of-sale or stock-control system. The stock alert is based on the stock values in the uploaded records. A real shop deployment would need a regularly updated inventory database and secure user access.
