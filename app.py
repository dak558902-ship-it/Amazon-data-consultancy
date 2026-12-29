import os
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Retail Business Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
DATA_DIR = r"C:\data"
CLEAN_DIR = os.path.join(DATA_DIR, "cleaned")
EXP_DIR = os.path.join(DATA_DIR, "module_05_expense_outputs")
WH_DIR = os.path.join(DATA_DIR, "module_06_warehouse_outputs")

MARKETPLACES = [
    "Ajio MRP", "Amazon MRP", "Amazon FBA MRP", "Flipkart MRP",
    "Limeroad MRP", "Myntra MRP", "Paytm MRP", "Snapdeal MRP",
]


def _load_csv(paths):
    """Return the first CSV path that exists, or None."""
    for p in paths:
        if os.path.exists(p):
            return pd.read_csv(p, low_memory=False), p
    return None, None


@st.cache_data(show_spinner=False)
def load_amazon():
    df, src = _load_csv([
        os.path.join(CLEAN_DIR, "amazon_sales_cleaned.csv"),
        os.path.join(DATA_DIR, "Amazon Sale Report.csv"),
    ])
    if df is None:
        return None, None
    df.drop(columns=["Unnamed: 22"], inplace=True, errors="ignore")
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df["Year_Month"] = df["Date"].dt.to_period("M").astype(str)
    if "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    if "Qty" in df.columns:
        df["Qty"] = pd.to_numeric(df["Qty"], errors="coerce").fillna(0)
    if "ship-state" in df.columns:
        df["ship-state-clean"] = df["ship-state"].astype(str).str.strip().str.upper()
    return df, src


@st.cache_data(show_spinner=False)
def load_international():
    df, src = _load_csv([
        os.path.join(CLEAN_DIR, "international_sales_cleaned.csv"),
        os.path.join(DATA_DIR, "International sale Report.csv"),
    ])
    if df is None:
        return None, None
    if "DATE" in df.columns:
        df = df[df["DATE"].astype(str).str.upper() != "DATE"].copy()
        df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
        df["Year_Month"] = df["DATE"].dt.to_period("M").astype(str)
    for col in ["PCS", "RATE", "GROSS AMT"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", "", regex=False).str.strip(),
                errors="coerce",
            )
    for col in ["CUSTOMER", "Style", "SKU", "Size"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan, "None": np.nan})
    return df, src


@st.cache_data(show_spinner=False)
def load_inventory():
    df, src = _load_csv([
        os.path.join(CLEAN_DIR, "sale_report_cleaned.csv"),
        os.path.join(DATA_DIR, "Sale Report.csv"),
    ])
    if df is None:
        return None, None
    df = df.drop_duplicates().copy()
    if "Stock" in df.columns:
        df["Stock"] = pd.to_numeric(df["Stock"], errors="coerce")
    for col in ["SKU Code", "Design No.", "Category", "Size", "Color"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan, "None": np.nan})
    return df, src


@st.cache_data(show_spinner=False)
def load_pricing():
    may, may_src = _load_csv([
        os.path.join(CLEAN_DIR, "may_2022_cleaned.csv"),
        os.path.join(DATA_DIR, "May-2022.csv"),
    ])
    pl, pl_src = _load_csv([
        os.path.join(CLEAN_DIR, "pl_march_2021_cleaned.csv"),
        os.path.join(DATA_DIR, "P  L March 2021.csv"),
    ])
    for df in (may, pl):
        if df is not None:
            for col in MARKETPLACES + ["TP", "TP 1", "TP 2", "MRP Old", "Final MRP Old"]:
                if col in df.columns:
                    df[col] = pd.to_numeric(
                        df[col].astype(str).str.replace(",", "", regex=False).str.replace("₹", "", regex=False).str.strip(),
                        errors="coerce",
                    )
            if "Sku" in df.columns:
                df["Sku"] = df["Sku"].astype(str).str.strip()
    return may, may_src, pl, pl_src


@st.cache_data(show_spinner=False)
def load_expenses():
    inc, _ = _load_csv([os.path.join(EXP_DIR, "Cleaned_Income.csv")])
    exp, _ = _load_csv([os.path.join(EXP_DIR, "Cleaned_Expenses.csv")])
    if inc is not None and exp is not None:
        inc["Amount"] = pd.to_numeric(inc["Amount"], errors="coerce")
        exp["Amount"] = pd.to_numeric(exp["Amount"], errors="coerce")
        return inc, exp, os.path.join(EXP_DIR, "Cleaned_Expenses.csv")

    raw_path = os.path.join(DATA_DIR, "Expense IIGF.csv")
    if not os.path.exists(raw_path):
        return None, None, None

    # Exact layout: row 0 titles, row 1 subheadings, row 2+ data; cols 1-2 Income, cols 3-4 Expense
    raw_df = pd.read_csv(raw_path, header=None, low_memory=False)
    rows = raw_df.iloc[2:].copy()

    def _to_num(s):
        return pd.to_numeric(
            s.astype(str).str.replace(",", "", regex=False).str.replace("₹", "", regex=False).str.strip(),
            errors="coerce",
        )

    inc_df = pd.DataFrame({
        "Particular": rows.iloc[:, 1].astype(str).str.strip(),
        "Amount": _to_num(rows.iloc[:, 2]),
    }).replace({"nan": np.nan, "None": np.nan, "": np.nan}).dropna(subset=["Amount"])

    exp_df = pd.DataFrame({
        "Particular": rows.iloc[:, 3].astype(str).str.strip(),
        "Amount": _to_num(rows.iloc[:, 4]),
    }).replace({"nan": np.nan, "None": np.nan, "": np.nan}).dropna(subset=["Amount"])

    recon_kw = ("total", "pending", "balance")
    inc_df = inc_df[~inc_df["Particular"].fillna("").str.lower().apply(lambda x: any(k in x for k in recon_kw))].reset_index(drop=True)
    exp_df = exp_df[~exp_df["Particular"].fillna("").str.lower().apply(lambda x: any(k in x for k in recon_kw))].reset_index(drop=True)
    return inc_df, exp_df, raw_path


def download_btn(df, filename, label="Download CSV"):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


# Load all datasets once
amz_df, amz_src = load_amazon()
intl_df, intl_src = load_international()
inv_df, inv_src = load_inventory()
may_df, may_src, pl_df, pl_src = load_pricing()
inc_df, exp_df, exp_src = load_expenses()
wh_exists = os.path.exists(os.path.join(DATA_DIR, "Cloud Warehouse Compersion Chart.csv"))

# ---------------------------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------------------------
st.sidebar.title("📊 Retail BI Dashboard")
section = st.sidebar.radio(
    "Navigate to Section",
    [
        "1. Executive Overview",
        "2. Amazon Sales",
        "3. International Sales",
        "4. Inventory Analytics",
        "5. Product Pricing",
        "6. Expenses & Warehouse Costs",
    ],
)
st.sidebar.divider()
st.sidebar.caption(f"Data directory: `{DATA_DIR}`")

# ---------------------------------------------------------------------------
# 1. Executive Overview
# ---------------------------------------------------------------------------
if section == "1. Executive Overview":
    st.title("Retail Business Intelligence — Executive Overview")
    st.caption("Consolidated KPIs across all six analysis modules.")

    c1, c2, c3, c4 = st.columns(4)
    if amz_df is not None and "Status" in amz_df.columns and "Amount" in amz_df.columns:
        delivered = amz_df[amz_df["Status"] == "Shipped - Delivered to Buyer"]
        c1.metric("Amazon Revenue Proxy", f"₹{delivered['Amount'].sum():,.0f}")
    else:
        c1.metric("Amazon Revenue Proxy", "N/A")

    if intl_df is not None and "GROSS AMT" in intl_df.columns:
        c2.metric("International Gross Sales", f"₹{intl_df['GROSS AMT'].sum():,.0f}")
    else:
        c2.metric("International Gross Sales", "N/A")

    if inv_df is not None and "Stock" in inv_df.columns:
        c3.metric("Total Recorded Stock", f"{inv_df['Stock'].sum():,.0f} units")
    else:
        c3.metric("Total Recorded Stock", "N/A")

    if inc_df is not None and exp_df is not None:
        c4.metric("IIGF Net Balance", f"₹{(inc_df['Amount'].sum() - exp_df['Amount'].sum()):,.0f}")
    else:
        c4.metric("IIGF Net Balance", "N/A")

    st.subheader("Dataset Availability")
    status_df = pd.DataFrame([
        {"Module": "01 - Amazon Sales", "Loaded": amz_df is not None, "Rows": len(amz_df) if amz_df is not None else 0, "Source": amz_src or "Missing"},
        {"Module": "02 - International Sales", "Loaded": intl_df is not None, "Rows": len(intl_df) if intl_df is not None else 0, "Source": intl_src or "Missing"},
        {"Module": "03 - Inventory (Sale Report)", "Loaded": inv_df is not None, "Rows": len(inv_df) if inv_df is not None else 0, "Source": inv_src or "Missing"},
        {"Module": "04 - Pricing (May-2022)", "Loaded": may_df is not None, "Rows": len(may_df) if may_df is not None else 0, "Source": may_src or "Missing"},
        {"Module": "04 - Pricing (P L March 2021)", "Loaded": pl_df is not None, "Rows": len(pl_df) if pl_df is not None else 0, "Source": pl_src or "Missing"},
        {"Module": "05 - Expenses (IIGF)", "Loaded": exp_df is not None, "Rows": len(exp_df) if exp_df is not None else 0, "Source": exp_src or "Missing"},
        {"Module": "06 - Warehouse Comparison", "Loaded": wh_exists, "Rows": 51 if wh_exists else 0, "Source": os.path.join(DATA_DIR, "Cloud Warehouse Compersion Chart.csv") if wh_exists else "Missing"},
    ])
    st.dataframe(status_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# 2. Amazon Sales
# ---------------------------------------------------------------------------
elif section == "2. Amazon Sales":
    st.title("Amazon Sales Analytics")
    if amz_df is None:
        st.error("Amazon Sale Report CSV not found in C:\\data\\ or C:\\data\\cleaned\\.")
        st.stop()

    with st.sidebar.expander("Amazon Filters", expanded=True):
        cats = sorted(amz_df["Category"].dropna().unique().tolist()) if "Category" in amz_df.columns else []
        sel_cats = st.multiselect("Category", cats)
        states = sorted(amz_df["ship-state-clean"].dropna().unique().tolist()) if "ship-state-clean" in amz_df.columns else []
        sel_states = st.multiselect("State", states)

    fdf = amz_df.copy()
    if sel_cats:
        fdf = fdf[fdf["Category"].isin(sel_cats)]
    if sel_states:
        fdf = fdf[fdf["ship-state-clean"].isin(sel_states)]

    delivered = fdf[fdf["Status"] == "Shipped - Delivered to Buyer"] if "Status" in fdf.columns else fdf
    rev_proxy = delivered["Amount"].sum() if "Amount" in delivered.columns else 0
    deliv_orders = delivered["Order ID"].nunique() if "Order ID" in delivered.columns else 0
    all_orders = fdf["Order ID"].nunique() if "Order ID" in fdf.columns else len(fdf)
    matched_aov = rev_proxy / deliv_orders if deliv_orders else 0
    cancelled_orders = fdf[fdf["Status"].str.contains("Cancelled", case=False, na=False)]["Order ID"].nunique() if "Status" in fdf.columns else 0
    cancel_rate = (cancelled_orders / all_orders * 100) if all_orders else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue Proxy (Delivered)", f"₹{rev_proxy:,.0f}")
    c2.metric("Delivered Unique Orders", f"{deliv_orders:,}")
    c3.metric("Matched AOV", f"₹{matched_aov:,.2f}")
    c4.metric("Unique Cancellation Rate", f"{cancel_rate:.2f}%")
    st.caption("Note: Revenue proxy reflects only records labeled `Shipped - Delivered to Buyer`, not accounting-recognized revenue.")

    col_a, col_b = st.columns(2)
    if "Year_Month" in fdf.columns:
        monthly = fdf.groupby("Year_Month").agg(unique_orders=("Order ID", "nunique")).reset_index().sort_values("Year_Month")
        col_a.plotly_chart(px.bar(monthly, x="Year_Month", y="unique_orders", title="Monthly Unique Orders"), use_container_width=True)
    if "Category" in fdf.columns and "Qty" in fdf.columns:
        cat_perf = fdf.groupby("Category")["Qty"].sum().reset_index().sort_values("Qty", ascending=False)
        col_b.plotly_chart(px.bar(cat_perf, x="Qty", y="Category", orientation="h", title="Quantity by Category (All Statuses)"), use_container_width=True)

    if "ship-state-clean" in fdf.columns:
        top_states = fdf.groupby("ship-state-clean")["Order ID"].nunique().reset_index(name="Unique_Orders").sort_values("Unique_Orders", ascending=False).head(10)
        st.plotly_chart(px.bar(top_states, x="ship-state-clean", y="Unique_Orders", title="Top 10 States by Unique Orders"), use_container_width=True)

    with st.expander("View Filtered Data"):
        st.dataframe(fdf.head(200), use_container_width=True)
        download_btn(fdf.head(50000), "amazon_sales_filtered.csv", "Download Filtered CSV (up to 50k rows)")

# ---------------------------------------------------------------------------
# 3. International Sales
# ---------------------------------------------------------------------------
elif section == "3. International Sales":
    st.title("International Sales Analytics")
    if intl_df is None:
        st.error("International sale Report CSV not found.")
        st.stop()

    with st.sidebar.expander("International Filters", expanded=True):
        custs = sorted(intl_df["CUSTOMER"].dropna().unique().tolist()) if "CUSTOMER" in intl_df.columns else []
        sel_custs = st.multiselect("Customer", custs)
        sizes = sorted(intl_df["Size"].dropna().unique().tolist()) if "Size" in intl_df.columns else []
        sel_sizes = st.multiselect("Size", sizes)

    fdf = intl_df.copy()
    if sel_custs:
        fdf = fdf[fdf["CUSTOMER"].isin(sel_custs)]
    if sel_sizes:
        fdf = fdf[fdf["Size"].isin(sel_sizes)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Gross Sales", f"₹{fdf['GROSS AMT'].sum():,.0f}" if "GROSS AMT" in fdf.columns else "N/A")
    c2.metric("Total Units (PCS)", f"{fdf['PCS'].sum():,.0f}" if "PCS" in fdf.columns else "N/A")
    c3.metric("Avg Rate", f"₹{fdf['RATE'].mean():,.2f}" if "RATE" in fdf.columns else "N/A")
    c4.metric("Unique Customers", f"{fdf['CUSTOMER'].nunique():,}" if "CUSTOMER" in fdf.columns else "N/A")

    col_a, col_b = st.columns(2)
    if "Year_Month" in fdf.columns and "GROSS AMT" in fdf.columns:
        m = fdf.dropna(subset=["DATE"]).groupby("Year_Month")["GROSS AMT"].sum().reset_index().sort_values("Year_Month")
        col_a.plotly_chart(px.bar(m, x="Year_Month", y="GROSS AMT", title="Monthly International Sales Value"), use_container_width=True)
    if "CUSTOMER" in fdf.columns and "GROSS AMT" in fdf.columns:
        tc = fdf.groupby("CUSTOMER")["GROSS AMT"].sum().reset_index().sort_values("GROSS AMT", ascending=False).head(10)
        col_b.plotly_chart(px.bar(tc, x="GROSS AMT", y="CUSTOMER", orientation="h", title="Top 10 Customers"), use_container_width=True)

    prod_col = "SKU" if "SKU" in fdf.columns else "Style"
    if prod_col in fdf.columns and "PCS" in fdf.columns:
        tp = fdf.groupby(prod_col)["PCS"].sum().reset_index().sort_values("PCS", ascending=False).head(10)
        st.plotly_chart(px.bar(tp, x=prod_col, y="PCS", title=f"Top 10 Products by Units ({prod_col})"), use_container_width=True)

    with st.expander("View Filtered Data"):
        st.dataframe(fdf.head(200), use_container_width=True)
        download_btn(fdf, "international_sales_filtered.csv")

# ---------------------------------------------------------------------------
# 4. Inventory Analytics
# ---------------------------------------------------------------------------
elif section == "4. Inventory Analytics":
    st.title("Inventory Analytics")
    if inv_df is None:
        st.error("Sale Report CSV not found.")
        st.stop()

    with st.sidebar.expander("Inventory Filters", expanded=True):
        cats = sorted(inv_df["Category"].dropna().unique().tolist()) if "Category" in inv_df.columns else []
        sel_cats = st.multiselect("Category", cats)
        colors = sorted(inv_df["Color"].dropna().unique().tolist()) if "Color" in inv_df.columns else []
        sel_colors = st.multiselect("Color", colors)

    fdf = inv_df.copy()
    if sel_cats:
        fdf = fdf[fdf["Category"].isin(sel_cats)]
    if sel_colors:
        fdf = fdf[fdf["Color"].isin(sel_colors)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Stock Units", f"{fdf['Stock'].sum():,.0f}")
    c2.metric("Unique SKUs", f"{fdf['SKU Code'].nunique():,}" if "SKU Code" in fdf.columns else "N/A")
    c3.metric("Zero-Stock Records", f"{(fdf['Stock'] == 0).sum():,}")
    c4.metric("Missing Stock Records", f"{fdf['Stock'].isna().sum():,}")
    st.caption("Point-in-time inventory snapshot without sales dates; turnover and reorder points require transaction history.")

    col_a, col_b = st.columns(2)
    if "Category" in fdf.columns:
        cs = fdf.groupby("Category")["Stock"].sum().reset_index().sort_values("Stock", ascending=False).head(12)
        col_a.plotly_chart(px.bar(cs, x="Stock", y="Category", orientation="h", title="Top 12 Categories by Stock"), use_container_width=True)
    if "Size" in fdf.columns:
        ss = fdf.groupby("Size")["Stock"].sum().reset_index().sort_values("Stock", ascending=False).head(10)
        col_b.plotly_chart(px.bar(ss, x="Size", y="Stock", title="Top 10 Sizes by Stock"), use_container_width=True)

    if "Color" in fdf.columns:
        cl = fdf.groupby("Color")["Stock"].sum().reset_index().sort_values("Stock", ascending=False).head(10)
        st.plotly_chart(px.bar(cl, x="Color", y="Stock", title="Top 10 Colours by Stock"), use_container_width=True)

    zero_df = fdf[fdf["Stock"] == 0]
    with st.expander(f"Zero-Stock Records ({len(zero_df):,})"):
        st.dataframe(zero_df.head(200), use_container_width=True)
        download_btn(zero_df, "zero_stock_skus.csv", "Download Zero-Stock CSV")

# ---------------------------------------------------------------------------
# 5. Product Pricing
# ---------------------------------------------------------------------------
elif section == "5. Product Pricing":
    st.title("Product Pricing Consistency (March 2021 vs. May 2022)")
    if may_df is None or pl_df is None:
        st.error("May-2022.csv and/or P L March 2021.csv not found.")
        st.stop()

    comp = pd.DataFrame({
        "Platform": MARKETPLACES,
        "March 2021 Mean (₹)": [pl_df[c].mean() if c in pl_df.columns else np.nan for c in MARKETPLACES],
        "May 2022 Mean (₹)": [may_df[c].mean() if c in may_df.columns else np.nan for c in MARKETPLACES],
    })
    comp["Change (₹)"] = (comp["May 2022 Mean (₹)"] - comp["March 2021 Mean (₹)"]).round(2)

    melted = comp.melt(id_vars="Platform", value_vars=["March 2021 Mean (₹)", "May 2022 Mean (₹)"], var_name="Period", value_name="Avg MRP (₹)")
    st.plotly_chart(px.bar(melted, x="Platform", y="Avg MRP (₹)", color="Period", barmode="group", title="Average Marketplace MRP: March 2021 vs. May 2022"), use_container_width=True)

    st.dataframe(comp.round(2), use_container_width=True, hide_index=True)
    download_btn(comp, "pricing_comparison_2021_vs_2022.csv", "Download Comparison CSV")

    avail_mkts = [c for c in MARKETPLACES if c in may_df.columns]
    may_copy = may_df.copy()
    may_copy["price_spread"] = may_copy[avail_mkts].max(axis=1) - may_copy[avail_mkts].min(axis=1)
    inconsistent = may_copy[may_copy["price_spread"] > 0].sort_values("price_spread", ascending=False)
    st.subheader(f"Cross-Platform Price Inconsistencies in May-2022: {len(inconsistent):,} SKUs")
    st.dataframe(inconsistent[[c for c in ["Sku", "Style Id", "Category", "price_spread"] + avail_mkts if c in inconsistent.columns]].head(50), use_container_width=True)
    download_btn(inconsistent, "may_2022_price_inconsistencies.csv", "Download Inconsistent SKUs CSV")

# ---------------------------------------------------------------------------
# 6. Expenses & Warehouse Costs
# ---------------------------------------------------------------------------
elif section == "6. Expenses & Warehouse Costs":
    st.title("Expenses & Warehouse Cost Comparison")

    st.subheader("Part A: IIGF Recorded Receipts vs. Expenses")
    if inc_df is not None and exp_df is not None:
        tot_inc = inc_df["Amount"].sum()
        tot_exp = exp_df["Amount"].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Recorded Receipts", f"₹{tot_inc:,.2f}")
        c2.metric("Total Recorded Expenses", f"₹{tot_exp:,.2f}")
        c3.metric("Net Balance (Shortfall)", f"₹{(tot_inc - tot_exp):,.2f}")
        st.caption("Excludes the `Pending Amount` (-3,095) reconciliation row so it is not double-counted as an expense.")

        cat_exp = exp_df.groupby("Particular")["Amount"].sum().reset_index().sort_values("Amount", ascending=False)
        st.plotly_chart(px.bar(cat_exp, x="Amount", y="Particular", orientation="h", title="IIGF Recorded Expenses by Particular (₹)"), use_container_width=True)
        download_btn(cat_exp, "iigf_expense_breakdown.csv", "Download Expense Breakdown CSV")
    else:
        st.warning("Expense IIGF.csv not found.")

    st.divider()
    st.subheader("Part B: Warehouse Provider Scenario Simulator (Shiprocket vs. INCREFF)")
    s1, s2, s3, s4 = st.columns(4)
    inbound_u = s1.number_input("Monthly Inbound Units", min_value=0, value=2000, step=100)
    outbound_u = s2.number_input("Monthly Outbound Units", min_value=0, value=1800, step=100)
    return_u = s3.number_input("Monthly Customer Returns", min_value=0, value=270, step=50)
    storage_cft = s4.number_input("Monthly Storage (Cft)", min_value=0, value=800, step=100)

    sr_monthly = st.checkbox("Assume Shiprocket ₹25.00/Cft storage fee is monthly (uncheck if daily)", value=True)

    sr_cost = inbound_u * 4.0 + outbound_u * 7.0 + return_u * 6.0 + storage_cft * (25.0 if sr_monthly else 25.0 * 30)
    inc_cost = inbound_u * 4.0 + outbound_u * 11.0 + return_u * 15.5 + storage_cft * (0.15 * 30)

    sim_df = pd.DataFrame([
        {"Provider": "Shiprocket", "Estimated Monthly Cost (₹)": round(sr_cost, 2)},
        {"Provider": "INCREFF", "Estimated Monthly Cost (₹)": round(inc_cost, 2)},
    ])
    col_l, col_r = st.columns([2, 1])
    col_l.plotly_chart(px.bar(sim_df, x="Provider", y="Estimated Monthly Cost (₹)", color="Provider", title="Simulated Monthly Warehouse Cost"), use_container_width=True)
    cheaper = "Shiprocket" if sr_cost < inc_cost else "INCREFF"
    col_r.metric("Lower-Cost Provider", cheaper, f"Saves ₹{abs(sr_cost - inc_cost):,.0f}/mo")
    col_r.dataframe(sim_df, use_container_width=True, hide_index=True)