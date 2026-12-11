
from pathlib import Path

import pandas as pd
import matplotlib

# Use a non-GUI backend (suitable for Docker)
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "billing_data.csv"

OUTPUT_DIR = BASE_DIR / "visualizations" / "generated_charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# LOAD BILLING DATA
# ==================================================

def load_billing_data():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {CSV_FILE}"
        )

    df = pd.read_csv(CSV_FILE)

    # Clean column names
    df.columns = df.columns.str.strip()

    required_columns = [
        "Date",
        "Bill Number",
        "Branch",
        "Net amount",
        "Item quantity",
        "Total amount",
        "Item_r_service",
        "Status"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Convert date
    df["Date"] = pd.to_datetime(
        df["Date"].astype(str).str.strip(),
        format="%d-%m-%Y",
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "Net amount",
        "Total amount",
        "Item quantity"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Clean text columns
    text_columns = [
        "Bill Number",
        "Branch",
        "Item_r_service",
        "Status"
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    # Remove invalid dates
    df = df.dropna(subset=["Date"])

    if df.empty:
        raise ValueError("No valid billing records found.")

    print("\nBilling data loaded successfully!")
    print("Total records:", len(df))

    return df


# ==================================================
# COMMON HELPER FUNCTIONS
# ==================================================

def print_dataframe(title, df):

    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)
    print("Rows returned:", len(df))

    if not df.empty:
        print(df.head(5).to_string(index=False))
    else:
        print("No data returned.")


def format_date_axis(ax):

    ax.xaxis.set_major_locator(
        mdates.MonthLocator()
    )

    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%b %Y")
    )

    ax.tick_params(
        axis="x",
        rotation=35,
        labelsize=8
    )


def format_number_axis(ax):

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda x, _: f"{x:,.0f}"
        )
    )


def format_amount_axis(ax):

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda x, _: f"{x:,.2f}"
        )
    )


def combine_top_services(df, value_column, top_n=8):

    if df.empty:
        return df

    df = df.copy()

    top = df.nlargest(
        top_n,
        value_column
    ).copy()

    other_value = df.loc[
        ~df.index.isin(top.index),
        value_column
    ].sum()

    if other_value > 0:

        other = pd.DataFrame({
            "Item_r_service": ["Other Services"],
            value_column: [other_value]
        })

        top = pd.concat(
            [top, other],
            ignore_index=True
        )

    return top


def add_pie_chart(
    ax,
    df,
    value_column,
    label_column,
    title,
    donut=False
):

    if df.empty or df[value_column].sum() <= 0:

        ax.set_title(title)
        ax.text(
            0.5, 0.5,
            "No data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )
        return

    values = df[value_column]

    labels = df[label_column].astype(str)

    wedges, _, _ = ax.pie(
        values,
        labels=None,
        autopct="%1.1f%%",
        pctdistance=0.78 if donut else 0.65,
        startangle=90,
        textprops={"fontsize": 8},
        wedgeprops={
            "width": 0.42 if donut else 1,
            "edgecolor": "white",
            "linewidth": 1
        }
    )

    ax.legend(
        wedges,
        labels,
        title=label_column.replace("_", " "),
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        fontsize=7,
        title_fontsize=8
    )

    ax.set_title(
        title,
        fontsize=11,
        fontweight="bold"
    )

    ax.set_aspect("equal")


def add_branch_bar_chart(
    ax,
    df,
    value_column,
    title,
    color
):

    if df.empty:

        ax.set_title(title)
        ax.text(
            0.5, 0.5,
            "No data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )
        return

    df = df.dropna(
        subset=["Branch", value_column]
    ).copy()

    if df.empty:
        ax.set_title(title)
        return

    df["Branch"] = df["Branch"].astype(str)

    positions = list(range(len(df)))

    ax.barh(
        positions,
        df[value_column],
        color=color
    )

    ax.set_yticks(
        positions,
        labels=df["Branch"].tolist()
    )

    ax.invert_yaxis()

    ax.set_title(
        title,
        fontsize=11,
        fontweight="bold"
    )

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    ax.tick_params(
        axis="y",
        labelsize=9
    )


def show_no_data(ax, title):

    ax.set_title(title)

    ax.text(
        0.5, 0.5,
        "No data available",
        ha="center",
        va="center",
        transform=ax.transAxes
    )


def style_dashboard(fig, axes, title):

    fig.suptitle(
        title,
        fontsize=19,
        fontweight="bold",
        color="#17365D"
    )

    for ax in axes.flat:

        ax.title.set_fontsize(11)
        ax.title.set_fontweight("bold")
        ax.set_facecolor("#FAFCFE")

    fig.subplots_adjust(
        left=0.08,
        right=0.94,
        top=0.91,
        bottom=0.10,
        wspace=0.40,
        hspace=0.43
    )


def save_dashboard(fig, filename):

    output_path = OUTPUT_DIR / filename

    fig.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nChart saved: {output_path}")


# ==================================================
# REVENUE ANALYTICS
# ==================================================

def revenue_visualizations(df):

    # 1. DATE-WISE REVENUE

    date_df = (
        df.groupby("Date", as_index=False)
        ["Net amount"]
        .sum()
        .rename(columns={
            "Date": "bill_date",
            "Net amount": "revenue"
        })
        .sort_values("bill_date")
    )

    print_dataframe(
        "DATE-WISE REVENUE",
        date_df
    )

    # 2. MONTH-WISE REVENUE

    month_df = df.copy()

    month_df["bill_month"] = (
        month_df["Date"].dt.to_period("M")
        .dt.to_timestamp()
    )

    month_df = (
        month_df.groupby("bill_month", as_index=False)
        ["Net amount"]
        .sum()
        .rename(columns={"Net amount": "revenue"})
        .sort_values("bill_month")
    )

    print_dataframe(
        "MONTH-WISE REVENUE",
        month_df
    )

    # 3. BRANCH-WISE REVENUE

    branch_df = (
        df.groupby("Branch", as_index=False)
        ["Net amount"]
        .sum()
        .rename(columns={"Net amount": "revenue"})
        .sort_values("revenue", ascending=False)
    )

    print_dataframe(
        "BRANCH-WISE REVENUE",
        branch_df
    )

    # 4. SERVICE-WISE REVENUE

    service_df = (
        df.groupby("Item_r_service", as_index=False)
        ["Net amount"]
        .sum()
        .rename(columns={"Net amount": "revenue"})
        .sort_values("revenue", ascending=False)
    )

    service_df = combine_top_services(
        service_df,
        "revenue"
    )

    print_dataframe(
        "SERVICE-WISE REVENUE",
        service_df
    )

    # 5. STATUS-WISE REVENUE

    status_df = (
        df.groupby("Status", as_index=False)
        ["Net amount"]
        .sum()
        .rename(columns={"Net amount": "revenue"})
    )

    print_dataframe(
        "STATUS-WISE REVENUE",
        status_df
    )

    # ==================================================
    # CREATE REVENUE DASHBOARD
    # ==================================================

    fig, axes = plt.subplots(
        2,
        3,
        figsize=(21, 13)
    )

    # CHART 1: DATE-WISE REVENUE

    if not date_df.empty:

        axes[0, 0].plot(
            date_df["bill_date"],
            date_df["revenue"],
            color="#16865B",
            linewidth=2
        )

        format_date_axis(axes[0, 0])
        format_amount_axis(axes[0, 0])

        axes[0, 0].set_xlabel("Date")
        axes[0, 0].set_ylabel("Revenue")

        axes[0, 0].grid(
            axis="y",
            alpha=0.25
        )

    else:
        show_no_data(
            axes[0, 0],
            "Date-wise Revenue Trend"
        )

    axes[0, 0].set_title("Date-wise Revenue Trend")

    # CHART 2: MONTH-WISE REVENUE

    if not month_df.empty:

        month_labels = month_df[
            "bill_month"
        ].dt.strftime("%b %Y")

        axes[0, 1].bar(
            month_labels,
            month_df["revenue"],
            color="#4682B4",
            edgecolor="white"
        )

        axes[0, 1].tick_params(
            axis="x",
            rotation=40,
            labelsize=8
        )

        format_amount_axis(axes[0, 1])

        axes[0, 1].set_xlabel("Month")
        axes[0, 1].set_ylabel("Revenue")

        axes[0, 1].grid(
            axis="y",
            alpha=0.25
        )

        axes[0, 1].set_axisbelow(True)

    else:
        show_no_data(
            axes[0, 1],
            "Month-wise Revenue"
        )

    axes[0, 1].set_title("Month-wise Revenue")

    # CHART 3: BRANCH-WISE REVENUE

    add_branch_bar_chart(
        axes[0, 2],
        branch_df,
        "revenue",
        "Branch-wise Revenue",
        "#E89B35"
    )

    axes[0, 2].set_xlabel("Revenue")
    format_amount_axis(axes[0, 2])

    # CHART 4: SERVICE-WISE REVENUE

    add_pie_chart(
        axes[1, 0],
        service_df,
        "revenue",
        "Item_r_service",
        "Service-wise Revenue Contribution"
    )

    # CHART 5: STATUS-WISE REVENUE

    add_pie_chart(
        axes[1, 1],
        status_df,
        "revenue",
        "Status",
        "Sales vs Sales Returned Revenue",
        donut=True
    )

    # CHART 6: MONTHLY REVENUE SCATTER

    if not month_df.empty:

        axes[1, 2].scatter(
            month_df["bill_month"],
            month_df["revenue"],
            color="#8E44AD",
            s=65,
            alpha=0.8
        )

        format_date_axis(axes[1, 2])
        format_amount_axis(axes[1, 2])

        axes[1, 2].set_xlabel("Month")
        axes[1, 2].set_ylabel("Revenue")

        axes[1, 2].grid(
            axis="y",
            alpha=0.25
        )

    else:
        show_no_data(
            axes[1, 2],
            "Monthly Revenue Distribution"
        )

    axes[1, 2].set_title(
        "Monthly Revenue Distribution"
    )

    style_dashboard(
        fig,
        axes,
        "EYE HOSPITAL - REVENUE ANALYTICS"
    )

    save_dashboard(
        fig,
        "revenue_analytics.png"
    )


# ==================================================
# BILL COUNT ANALYTICS
# ==================================================

def bill_count_visualizations(df):

    # 1. DATE-WISE BILL COUNT

    date_df = (
        df.groupby("Date")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .rename(columns={"Date": "bill_date"})
        .sort_values("bill_date")
    )

    print_dataframe(
        "DATE-WISE BILL COUNT",
        date_df
    )

    # 2. MONTH-WISE BILL COUNT

    monthly_data = df.copy()

    monthly_data["bill_month"] = (
        monthly_data["Date"].dt.to_period("M")
        .dt.to_timestamp()
    )

    month_df = (
        monthly_data.groupby("bill_month")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values("bill_month")
    )

    print_dataframe(
        "MONTH-WISE BILL COUNT",
        month_df
    )

    # 3. BRANCH-WISE BILL COUNT

    branch_df = (
        df.groupby("Branch")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values("total_bills", ascending=False)
    )

    print_dataframe(
        "BRANCH-WISE BILL COUNT",
        branch_df
    )

    # 4. STATUS-WISE BILL COUNT

    status_df = (
        df.groupby("Status")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
    )

    print_dataframe(
        "STATUS-WISE BILL COUNT",
        status_df
    )

    # 5. SERVICE-WISE BILL COUNT

    service_df = (
        df.groupby("Item_r_service")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values("total_bills", ascending=False)
    )

    service_df = combine_top_services(
        service_df,
        "total_bills"
    )

    print_dataframe(
        "SERVICE-WISE BILL COUNT",
        service_df
    )

    # 6. DAILY BILL COUNT DISTRIBUTION

    histogram_df = date_df.copy()

    # ==================================================
    # CREATE BILL COUNT DASHBOARD
    # ==================================================

    fig, axes = plt.subplots(
        2,
        3,
        figsize=(21, 13)
    )

    # CHART 1: DATE-WISE BILL COUNT

    if not date_df.empty:

        axes[0, 0].plot(
            date_df["bill_date"],
            date_df["total_bills"],
            color="#244A8F",
            linewidth=2
        )

        format_date_axis(axes[0, 0])
        format_number_axis(axes[0, 0])

        axes[0, 0].set_xlabel("Date")
        axes[0, 0].set_ylabel("Total Bills")

        axes[0, 0].grid(
            axis="y",
            alpha=0.25
        )

    else:
        show_no_data(
            axes[0, 0],
            "Date-wise Bill Count"
        )

    axes[0, 0].set_title("Date-wise Bill Count")

    # CHART 2: MONTH-WISE BILL COUNT

    if not month_df.empty:

        month_labels = month_df[
            "bill_month"
        ].dt.strftime("%b %Y")

        axes[0, 1].bar(
            month_labels,
            month_df["total_bills"],
            color="#6495ED",
            edgecolor="white"
        )

        axes[0, 1].tick_params(
            axis="x",
            rotation=40,
            labelsize=8
        )

        format_number_axis(axes[0, 1])

        axes[0, 1].set_xlabel("Month")
        axes[0, 1].set_ylabel("Total Bills")

        axes[0, 1].grid(
            axis="y",
            alpha=0.25
        )

        axes[0, 1].set_axisbelow(True)

    else:
        show_no_data(
            axes[0, 1],
            "Month-wise Bill Count"
        )

    axes[0, 1].set_title("Month-wise Bill Count")

    # CHART 3: BRANCH-WISE BILL COUNT

    add_branch_bar_chart(
        axes[0, 2],
        branch_df,
        "total_bills",
        "Branch-wise Bill Count",
        "#E67E22"
    )

    axes[0, 2].set_xlabel("Total Bills")
    format_number_axis(axes[0, 2])

    # CHART 4: STATUS-WISE BILL COUNT

    add_pie_chart(
        axes[1, 0],
        status_df,
        "total_bills",
        "Status",
        "Sales vs Sales Returned Bill Count"
    )

    # CHART 5: SERVICE-WISE BILL COUNT

    add_pie_chart(
        axes[1, 1],
        service_df,
        "total_bills",
        "Item_r_service",
        "Service-wise Bill Count Distribution",
        donut=True
    )

    # CHART 6: DAILY BILL COUNT HISTOGRAM

    if not histogram_df.empty:

        axes[1, 2].hist(
            histogram_df["total_bills"],
            bins=10,
            color="#239B91",
            edgecolor="white",
            linewidth=1.2
        )

        axes[1, 2].set_xlabel(
            "Number of Bills per Day"
        )

        axes[1, 2].set_ylabel(
            "Number of Days"
        )

        format_number_axis(axes[1, 2])

        axes[1, 2].grid(
            axis="y",
            alpha=0.25
        )

        axes[1, 2].set_axisbelow(True)

    else:
        show_no_data(
            axes[1, 2],
            "Daily Bill Count Distribution"
        )

    axes[1, 2].set_title(
        "Daily Bill Count Distribution"
    )

    style_dashboard(
        fig,
        axes,
        "EYE HOSPITAL - BILL COUNT ANALYTICS"
    )

    save_dashboard(
        fig,
        "bill_count_analytics.png"
    )


# ==================================================
# MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        print("\nLoading billing dataset...")

        billing_df = load_billing_data()

        print("\nGenerating Revenue Analytics...")

        revenue_visualizations(billing_df)

        print("\nGenerating Bill Count Analytics...")

        bill_count_visualizations(billing_df)

        print("\nBoth dashboards generated successfully!")

        print("\nOutput folder:", OUTPUT_DIR)

    except Exception as error:

        print("\nVisualization failed:", error)

        raise
