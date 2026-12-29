# Retail Business Intelligence & Sales Optimization

An end-to-end **Retail Business Intelligence** pipeline and interactive **Streamlit + Plotly** dashboard that consolidates seven disconnected retail CSV datasets into one decision-support application.

---

## Project Overview

This project follows a structured 6-phase analytics workflow—moving from raw data inspection and quality logging through cleaning, domain-specific EDA, executive consolidation, and interactive dashboard deployment:

| Phase | Focus Area | Key Deliverable |
| :--- | :--- | :--- |
| **Phase 01** | Data Inspection | Structural audit of all 7 raw CSV datasets (`01_Data_Inspection.ipynb`) |
| **Phase 02** | Data Quality Assessment | Missing values, duplicates, and cleaning decision logs (`02_Data_Quality_Assessment.ipynb`) |
| **Phase 03** | Data Cleaning | Standardized dates, numeric fields, and cleaned CSV exports (`03_Data_Cleaning.ipynb`) |
| **Phase 04** | Domain-Specific EDA (Modules 01–06) | Sales, Inventory, Pricing, IIGF Expenses, and Warehouse Cost notebooks (`04_`–`09_`) |
| **Phase 05** | Consolidation & Strategy | Executive KPI Scorecard & prioritized action roadmap (`10_Consolidated_Business_Insights.ipynb`) |
| **Phase 06** | Interactive Dashboard | Streamlit + Plotly web app (`app.py`) |

---

## Datasets Covered

1. `Amazon Sale Report.csv` — Domestic marketplace orders, statuses, categories, and shipping states.
2. `International sale Report.csv` — International gross sales, unit quantities (`PCS`), sizes, and customer demand.
3. `Sale Report.csv` — Point-in-time inventory snapshot across SKUs, categories, sizes, and colors.
4. `May-2022.csv` & `P  L March 2021.csv` — Product pricing and MRP data across 8 marketplaces.
5. `Expense IIGF.csv` — Side-by-side recorded receipts (`₹5,000`) and expenses (`₹8,095`) with reconciliation rows.
6. `Cloud Warehouse Compersion Chart.csv` — Shiprocket vs. INCREFF pricing, operational scope, and SLA targets.

---

## Dashboard Sections (`app.py`)

* **1. Executive Overview:** Consolidated KPI cards and live dataset availability status.
* **2. Amazon Sales:** Delivered-only revenue proxy (`Shipped - Delivered to Buyer`), unique order trends, matched AOV, cancellation rate, and state/category filters.
* **3. International Sales:** Monthly gross sales trends, top customers, top products, and size demand.
* **4. Inventory Analytics:** Stock distribution by category, size, and color, plus downloadable zero-stock SKU records.
* **5. Product Pricing:** March 2021 vs. May 2022 marketplace MRP comparisons and cross-platform price spread auditing.
* **6. Expenses & Warehouse Costs:** Reconciled IIGF receipts vs. expenses (excluding `Pending Amount` reconciliation rows) and an interactive **Shiprocket vs. INCREFF** monthly cost simulator.

---

## Project Structure

```text
Retail_Business_Intelligence/
├── app.py
├── requirements.txt
├── README.md
└── notebooks/
    ├── 01_Data_Inspection.ipynb
    ├── 02_Data_Quality_Assessment.ipynb
    ├── 03_Data_Cleaning.ipynb
    ├── 04_Business_EDA.ipynb
    ├── 05_International_Sales_EDA.ipynb
    ├── 06_Inventory_EDA.ipynb
    ├── 07_Pricing_Consistency_EDA.ipynb
    ├── 08_Expense_Cost_Analysis.ipynb
    ├── 09_Warehouse_Cost_Comparison_Analysis.ipynb
    └── 10_Consolidated_Business_Insights.ipynb
