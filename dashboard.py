
import streamlit as st
import pandas as pd
import plotly.express as px

from py_files.common_utils import fetch_query_results


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Billing Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Billing Analytics Dashboard")
st.caption("Explore billing, revenue, branch performance and sales returns.")


# FETCH DATA FROM MYSQL
@st.cache_data(ttl=60)
def load_data():

    query = """
    SELECT
        `Date`,
        `Bill Number`,
        Branch,
        `Net amount`,
        `Item_r_service`,
        Status
    FROM billing_data;
    """

    headers, results = fetch_query_results(query)

    df = pd.DataFrame(results, columns=headers)

    df["Net amount"] = pd.to_numeric(
        df["Net amount"], errors="coerce"
    )

    df["Date"] = pd.to_datetime(
        df["Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    return df.dropna(subset=["Date", "Net amount"])


df = load_data()


# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

branches = sorted(df["Branch"].dropna().unique())

selected_branches = st.sidebar.multiselect(
    "Select Branch",
    branches,
    default=branches
)

statuses = sorted(df["Status"].dropna().unique())

selected_statuses = st.sidebar.multiselect(
    "Select Status",
    statuses,
    default=statuses
)


# FILTER DATA
filtered_df = df[
    (df["Branch"].isin(selected_branches)) &
    (df["Status"].isin(selected_statuses))
].copy()


# KPI CALCULATIONS
sales_amount = filtered_df.loc[
    filtered_df["Status"] == "Sales",
    "Net amount"
].sum()

returns_amount = filtered_df.loc[
    filtered_df["Status"] == "Sales Returned",
    "Net amount"
].sum()

total_bills = filtered_df["Bill Number"].nunique()


# KPI CARDS
st.subheader("Business Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Sales",
    f"₹{sales_amount:,.2f}"
)

col2.metric(
    "Sales Returns",
    f"₹{returns_amount:,.2f}"
)

col3.metric(
    "Number of Bills",
    f"{total_bills:,}"
)


st.divider()


# DATE-WISE REVENUE
st.subheader("Date-wise Revenue Trend")

sales_df = filtered_df[
    filtered_df["Status"] == "Sales"
]

date_revenue = (
    sales_df.groupby("Date")["Net amount"]
    .sum()
    .reset_index()
    .sort_values("Date")
)

if not date_revenue.empty:

    fig_date = px.line(
        date_revenue,
        x="Date",
        y="Net amount",
        markers=True,
        title="Daily Revenue"
    )

    st.plotly_chart(fig_date, use_container_width=True)

else:
    st.info("No sales records available for the selected filters.")


# BRANCH-WISE REVENUE
st.subheader("Branch-wise Revenue")

branch_revenue = (
    sales_df.groupby("Branch")["Net amount"]
    .sum()
    .reset_index()
    .sort_values("Net amount", ascending=False)
)

if not branch_revenue.empty:

    fig_branch = px.bar(
        branch_revenue,
        x="Branch",
        y="Net amount",
        color="Branch",
        title="Revenue by Branch"
    )

    st.plotly_chart(fig_branch, use_container_width=True)

else:
    st.info("No branch revenue data available.")


# PRODUCT-WISE REVENUE
st.subheader("Product-wise Revenue")

product_revenue = (
    sales_df.groupby("Item_r_service")["Net amount"]
    .sum()
    .reset_index()
    .sort_values("Net amount", ascending=False)
)

if not product_revenue.empty:

    fig_product = px.bar(
        product_revenue,
        x="Item_r_service",
        y="Net amount",
        title="Revenue by Product or Service",
        color="Net amount"
    )

    fig_product.update_layout(
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig_product, use_container_width=True)

else:
    st.info("No product revenue data available.")


# RAW DATA TABLE
st.subheader("Billing Records")

st.dataframe(
    filtered_df,
    use_container_width=True
)

st.caption("Dashboard data is retrieved from your MySQL billing_analytics database.")
