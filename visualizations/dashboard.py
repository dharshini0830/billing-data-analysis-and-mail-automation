
import sys
import importlib
import io
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

# =========================================
# PROJECT PATH
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# =========================================
# IMPORT LIBRARIES
# =========================================

try:
    st = importlib.import_module("streamlit")
except ModuleNotFoundError as exc:
    raise ModuleNotFoundError(
        "Install Streamlit using: pip install streamlit"
    ) from exc

try:
    pd = importlib.import_module("pandas")
except ModuleNotFoundError as exc:
    raise ModuleNotFoundError(
        "Install Pandas using: pip install pandas"
    ) from exc

try:
    px = importlib.import_module("plotly.express")
except ModuleNotFoundError as exc:
    raise ModuleNotFoundError(
        "Install Plotly using: pip install plotly"
    ) from exc

import analysis

# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Eye Hospital Billing Analytics",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Eye Hospital Billing Analytics")
st.markdown("### Revenue and Bill Count Dashboard")


# =========================================
# LOAD DATA
# =========================================

@st.cache_data
def load_data():

    csv_path = BASE_DIR / "billing_data.csv"

    df = pd.read_csv(csv_path)

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert date column
    raw_dates = df["Date"].astype(str).str.strip()

    df["Date"] = pd.to_datetime(
        raw_dates,
        format="%d-%m-%Y",
        errors="coerce"
    )

    # Try automatic parsing for remaining dates
    missing_dates = df["Date"].isna()

    df.loc[missing_dates, "Date"] = pd.to_datetime(
        raw_dates[missing_dates],
        errors="coerce",
        dayfirst=True
    )

    # Convert numeric columns
    numeric_columns = [
        "Net amount",
        "Total amount",
        "Item quantity"
    ]

    for column in numeric_columns:

        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Remove invalid dates
    df = df.dropna(subset=["Date"])

    # Clean text columns
    for column in [
        "Branch",
        "Status",
        "Item_r_service",
        "Bill Number"
    ]:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    return df


# =========================================
# BILLING ANALYTICS AUTOMATION
# =========================================

st.divider()

st.subheader("⚙️ Billing Analytics Automation")

st.write(
    "Click the button below to execute all billing analytics "
    "modules and send the execution report through Brevo."
)

if st.button(
    "▶ Run Billing Analysis",
    key="run_analysis",
    type="primary"
):

    output = io.StringIO()

    st.info("Billing Analytics execution started.")

    try:

        with st.spinner(
            "Running billing analytics and sending email..."
        ):

            # Capture print messages from analysis.py
            with redirect_stdout(output), redirect_stderr(output):

                analysis.main()

        execution_output = output.getvalue()

        st.subheader("Execution Output")

        if execution_output.strip():
            st.code(execution_output)
        else:
            st.info("No execution messages were generated.")

        # Check whether email sending failed internally
        if (
            "Success email sending failed" in execution_output
            or "Error email sending failed" in execution_output
            or "Brevo API error" in execution_output
            or "Email connection failed" in execution_output
        ):

            st.warning(
                "Billing analytics finished, but email sending "
                "may have failed. Check the execution output."
            )

        else:

            st.success(
                "Billing Analytics execution completed. "
                "Check the output above for the email status."
            )

        # Clear cached dashboard data
        load_data.clear()

    except Exception as error:

        st.subheader("Execution Output")

        if output.getvalue().strip():
            st.code(output.getvalue())

        st.error(
            f"Billing Analytics execution failed: {error}"
        )

        st.exception(error)


# =========================================
# COMMON HELPER FUNCTIONS
# =========================================

def apply_filters(
    data,
    date_range,
    branches,
    statuses,
    services
):

    filtered = data.copy()

    if (
        isinstance(date_range, (tuple, list))
        and len(date_range) == 2
    ):

        start_date, end_date = date_range

        if start_date and end_date:

            filtered = filtered[
                (filtered["Date"].dt.date >= start_date)
                &
                (filtered["Date"].dt.date <= end_date)
            ]

    filtered = filtered[
        filtered["Branch"].isin(branches)
        &
        filtered["Status"].isin(statuses)
        &
        filtered["Item_r_service"].isin(services)
    ]

    return filtered


def create_bill_level_data(data):

    if data.empty:

        return pd.DataFrame(
            columns=[
                "Bill Number",
                "Date",
                "Branch",
                "Status",
                "Total amount"
            ]
        )

    return (
        data.groupby("Bill Number", as_index=False)
        .agg({
            "Date": "first",
            "Branch": "first",
            "Status": "first",
            "Total amount": "max"
        })
    )


def show_empty_message(data):

    if data.empty:

        st.info(
            "No records available for the selected filters."
        )

        return True

    return False


def combine_top_services(data, value_column):

    result = (
        data.groupby("Item_r_service", as_index=False)[value_column]
        .sum()
        .sort_values(value_column, ascending=False)
    )

    if len(result) > 8:

        top = result.head(8).copy()

        other_value = (
            result.iloc[8:][value_column].sum()
        )

        other_row = pd.DataFrame({
            "Item_r_service": ["Other Services"],
            value_column: [other_value]
        })

        result = pd.concat(
            [top, other_row],
            ignore_index=True
        )

    return result


def add_kpi_metrics(data, title):

    bill_data = create_bill_level_data(data)

    total_revenue = data["Net amount"].sum()

    total_bills = data["Bill Number"].nunique()

    total_quantity = data["Item quantity"].sum()

    average_bill_value = (
        bill_data["Total amount"].mean()
        if not bill_data.empty else 0
    )

    st.subheader(title)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"₹{total_revenue:,.2f}"
    )

    col2.metric(
        "Total Bills",
        f"{total_bills:,}"
    )

    col3.metric(
        "Total Item Quantity",
        f"{total_quantity:,.0f}"
    )

    col4.metric(
        "Average Bill Value",
        f"₹{average_bill_value:,.2f}"
    )


# =========================================
# LOAD DASHBOARD DATA
# =========================================

df = load_data()

if df.empty:

    st.warning(
        "No valid billing records found in billing_data.csv."
    )

    st.stop()


# =========================================
# FILTER OPTIONS
# =========================================

all_branches = sorted(
    df["Branch"].dropna().unique().tolist()
)

all_statuses = sorted(
    df["Status"].dropna().unique().tolist()
)

all_services = sorted(
    df["Item_r_service"].dropna().unique().tolist()
)

min_date = df["Date"].min().date()

max_date = df["Date"].max().date()


# =========================================
# REVENUE FILTER PANEL
# =========================================

st.sidebar.title("Dashboard Filters")

with st.sidebar.expander(
    "💰 Revenue Filters",
    expanded=True
):

    revenue_dates = st.date_input(
        "Revenue Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="revenue_dates"
    )

    revenue_branches = st.multiselect(
        "Revenue Branch",
        options=all_branches,
        default=all_branches,
        key="revenue_branches"
    )

    revenue_status = st.multiselect(
        "Revenue Status",
        options=all_statuses,
        default=all_statuses,
        key="revenue_status"
    )

    revenue_services = st.multiselect(
        "Revenue Service",
        options=all_services,
        default=all_services,
        key="revenue_services"
    )


revenue_df = apply_filters(
    df,
    revenue_dates,
    revenue_branches,
    revenue_status,
    revenue_services
)


# =========================================
# BILL COUNT FILTER PANEL
# =========================================

with st.sidebar.expander(
    "🧾 Bill Count Filters",
    expanded=True
):

    bill_dates = st.date_input(
        "Bill Count Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="bill_dates"
    )

    bill_branches = st.multiselect(
        "Bill Count Branch",
        options=all_branches,
        default=all_branches,
        key="bill_branches"
    )

    bill_status = st.multiselect(
        "Bill Count Status",
        options=all_statuses,
        default=all_statuses,
        key="bill_status"
    )

    bill_services = st.multiselect(
        "Bill Count Service",
        options=all_services,
        default=all_services,
        key="bill_services"
    )


bill_count_df = apply_filters(
    df,
    bill_dates,
    bill_branches,
    bill_status,
    bill_services
)


# =========================================
# REVENUE DASHBOARD
# =========================================

st.header("💰 Revenue Analysis")

if show_empty_message(revenue_df):

    st.info(
        "Adjust the Revenue Filters in the sidebar "
        "to display charts."
    )

else:

    add_kpi_metrics(
        revenue_df,
        "Revenue Summary"
    )

    # -------------------------------------
    # 1. DATE-WISE REVENUE LINE CHART
    # -------------------------------------

    st.subheader("1. Date-Wise Revenue")

    daily_revenue = (
        revenue_df.groupby("Date", as_index=False)["Net amount"]
        .sum()
        .sort_values("Date")
    )

    fig1 = px.line(
        daily_revenue,
        x="Date",
        y="Net amount",
        markers=True,
        title="Daily Revenue Trend",
        labels={
            "Date": "Date",
            "Net amount": "Revenue (₹)"
        }
    )

    fig1.update_xaxes(
        tickformat="%b %Y",
        dtick="M1",
        tickangle=-45
    )

    fig1.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    # -------------------------------------
    # 2. MONTH-WISE REVENUE BAR CHART
    # -------------------------------------

    st.subheader("2. Month-Wise Revenue")

    monthly_revenue = (
        revenue_df.assign(
            Month=revenue_df["Date"].dt.to_period("M").astype(str)
        )
        .groupby("Month", as_index=False)["Net amount"]
        .sum()
    )

    fig2 = px.bar(
        monthly_revenue,
        x="Month",
        y="Net amount",
        text_auto=".2s",
        title="Monthly Revenue",
        labels={
            "Month": "Month",
            "Net amount": "Revenue (₹)"
        },
        color="Net amount",
        color_continuous_scale="Blues"
    )

    fig2.update_xaxes(tickangle=-45)

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # -------------------------------------
    # 3. BRANCH-WISE REVENUE
    # -------------------------------------

    st.subheader("3. Branch-Wise Revenue")

    branch_revenue = (
        revenue_df.groupby("Branch", as_index=False)["Net amount"]
        .sum()
        .sort_values("Net amount", ascending=True)
    )

    fig3 = px.bar(
        branch_revenue,
        x="Net amount",
        y="Branch",
        orientation="h",
        text_auto=".2s",
        title="Branch-Wise Revenue",
        labels={
            "Net amount": "Revenue (₹)",
            "Branch": "Branch"
        },
        color="Net amount",
        color_continuous_scale="Teal"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    # -------------------------------------
    # 4. SERVICE-WISE REVENUE PIE CHART
    # -------------------------------------

    st.subheader("4. Service-Wise Revenue")

    service_revenue = combine_top_services(
        revenue_df,
        "Net amount"
    )

    fig4 = px.pie(
        service_revenue,
        names="Item_r_service",
        values="Net amount",
        title="Service-Wise Revenue Distribution",
        hole=0
    )

    fig4.update_traces(
        textposition="inside",
        textinfo="percent"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    # -------------------------------------
    # 5. STATUS-WISE REVENUE DONUT CHART
    # -------------------------------------

    st.subheader("5. Status-Wise Revenue")

    status_revenue = (
        revenue_df.groupby("Status", as_index=False)["Net amount"]
        .sum()
    )

    fig5 = px.pie(
        status_revenue,
        names="Status",
        values="Net amount",
        title="Sales and Sales Returned Revenue",
        hole=0.5
    )

    fig5.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

    # -------------------------------------
    # 6. MONTHLY REVENUE SCATTER CHART
    # -------------------------------------

    st.subheader("6. Monthly Revenue Scatter Plot")

    fig6 = px.scatter(
        monthly_revenue,
        x="Month",
        y="Net amount",
        size="Net amount",
        color="Net amount",
        title="Monthly Revenue Distribution",
        labels={
            "Month": "Month",
            "Net amount": "Revenue (₹)"
        },
        color_continuous_scale="Viridis"
    )

    fig6.update_xaxes(tickangle=-45)

    st.plotly_chart(
        fig6,
        use_container_width=True
    )


# =========================================
# BILL COUNT DASHBOARD
# =========================================

st.divider()

st.header("🧾 Bill Count Analysis")

if show_empty_message(bill_count_df):

    st.info(
        "Adjust the Bill Count Filters in the sidebar "
        "to display charts."
    )

else:

    bill_level_df = create_bill_level_data(
        bill_count_df
    )

    add_kpi_metrics(
        bill_count_df,
        "Bill Count Summary"
    )

    # -------------------------------------
    # 1. DATE-WISE BILL COUNT LINE CHART
    # -------------------------------------

    st.subheader("1. Date-Wise Bill Count")

    daily_bills = (
        bill_level_df.groupby("Date", as_index=False)
        .agg(
            total_bills=("Bill Number", "nunique")
        )
        .sort_values("Date")
    )

    fig7 = px.line(
        daily_bills,
        x="Date",
        y="total_bills",
        markers=True,
        title="Daily Bill Count Trend",
        labels={
            "Date": "Date",
            "total_bills": "Number of Bills"
        }
    )

    fig7.update_xaxes(
        tickformat="%b %Y",
        dtick="M1",
        tickangle=-45
    )

    fig7.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(
        fig7,
        use_container_width=True
    )

    # -------------------------------------
    # 2. MONTH-WISE BILL COUNT BAR CHART
    # -------------------------------------

    st.subheader("2. Month-Wise Bill Count")

    monthly_bills = (
        bill_level_df.assign(
            Month=bill_level_df["Date"].dt.to_period("M").astype(str)
        )
        .groupby("Month", as_index=False)
        .agg(
            total_bills=("Bill Number", "nunique")
        )
    )

    fig8 = px.bar(
        monthly_bills,
        x="Month",
        y="total_bills",
        text_auto=True,
        title="Monthly Bill Count",
        labels={
            "Month": "Month",
            "total_bills": "Number of Bills"
        },
        color="total_bills",
        color_continuous_scale="Greens"
    )

    fig8.update_xaxes(tickangle=-45)

    st.plotly_chart(
        fig8,
        use_container_width=True
    )

    # -------------------------------------
    # 3. BRANCH-WISE BILL COUNT
    # -------------------------------------

    st.subheader("3. Branch-Wise Bill Count")

    branch_bills = (
        bill_level_df.groupby("Branch", as_index=False)
        .agg(
            total_bills=("Bill Number", "nunique")
        )
        .sort_values("total_bills", ascending=True)
    )

    fig9 = px.bar(
        branch_bills,
        x="total_bills",
        y="Branch",
        orientation="h",
        text_auto=True,
        title="Branch-Wise Bill Count",
        labels={
            "Branch": "Branch",
            "total_bills": "Number of Bills"
        },
        color="total_bills",
        color_continuous_scale="Oranges"
    )

    st.plotly_chart(
        fig9,
        use_container_width=True
    )

    # -------------------------------------
    # 4. STATUS-WISE BILL COUNT PIE CHART
    # -------------------------------------

    st.subheader("4. Status-Wise Bill Count")

    status_bills = (
        bill_level_df.groupby("Status", as_index=False)
        .agg(
            total_bills=("Bill Number", "nunique")
        )
    )

    fig10 = px.pie(
        status_bills,
        names="Status",
        values="total_bills",
        title="Sales and Sales Returned Bill Count"
    )

    fig10.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig10,
        use_container_width=True
    )

    # -------------------------------------
    # 5. SERVICE-WISE BILL COUNT DONUT
    # -------------------------------------

    st.subheader("5. Service-Wise Bill Count")

    service_bills = (
        bill_count_df.groupby("Item_r_service", as_index=False)
        .agg(
            total_bills=("Bill Number", "nunique")
        )
        .sort_values(
            "total_bills",
            ascending=False
        )
    )

    if len(service_bills) > 8:

        top_services = service_bills.head(8).copy()

        other_bills = (
            service_bills.iloc[8:]["total_bills"].sum()
        )

        other_row = pd.DataFrame({
            "Item_r_service": ["Other Services"],
            "total_bills": [other_bills]
        })

        service_bills = pd.concat(
            [top_services, other_row],
            ignore_index=True
        )

    fig11 = px.pie(
        service_bills,
        names="Item_r_service",
        values="total_bills",
        title="Service-Wise Bill Count",
        hole=0.5
    )

    fig11.update_traces(
        textposition="inside",
        textinfo="percent"
    )

    st.plotly_chart(
        fig11,
        use_container_width=True
    )

    # -------------------------------------
    # 6. DAILY BILL COUNT HISTOGRAM
    # -------------------------------------

    st.subheader("6. Daily Bill Count Distribution")

    fig12 = px.histogram(
        daily_bills,
        x="total_bills",
        nbins=15,
        title="Distribution of Daily Bill Counts",
        labels={
            "total_bills": "Bills Per Day",
            "count": "Number of Days"
        },
        color_discrete_sequence=["#636EFA"]
    )

    st.plotly_chart(
        fig12,
        use_container_width=True
    )


# =========================================
# BRANCH SUMMARY TABLE
# =========================================

st.divider()

st.header("📊 Branch-Wise Summary")

summary_df = (
    df.groupby("Branch", as_index=False)
    .agg(
        Total_Revenue=("Net amount", "sum"),
        Total_Quantity=("Item quantity", "sum"),
        Total_Bills=("Bill Number", "nunique")
    )
    .sort_values(
        "Total_Revenue",
        ascending=False
    )
)

summary_df["Total_Revenue"] = (
    summary_df["Total_Revenue"].round(2)
)

st.dataframe(
    summary_df,
    use_container_width=True,
    hide_index=True
)


# =========================================
# FOOTER
# =========================================

st.divider()

st.caption(
    "Eye Hospital Billing Analytics | "
    "Python | Pandas | Plotly | Streamlit"
)
