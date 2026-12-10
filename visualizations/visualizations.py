
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

from py_files.common_utils import fetch_query_results


# ==================================================
# COMMON HELPER FUNCTIONS
# ==================================================

def get_dataframe(query, title):

    headers, results = fetch_query_results(query)

    df = pd.DataFrame(results, columns=headers)

    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)
    print("Rows returned:", len(df))

    if not df.empty:
        print(df.head(5).to_string(index=False))
    else:
        print("No data returned.")

    return df


def convert_date_column(df, column, date_format=None):

    if df.empty:
        return df

    df = df.copy()

    df[column] = pd.to_datetime(
        df[column],
        format=date_format,
        errors="coerce"
    )

    return df


def convert_numeric_column(df, column):

    if df.empty:
        return df

    df = df.copy()

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    return df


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
        FuncFormatter(lambda x, _: f"{x:,.0f}")
    )


def format_amount_axis(ax):

    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"{x:,.2f}")
    )


def combine_top_services(df, value_column, top_n=8):

    if df.empty:
        return df

    df = df.copy()

    df[value_column] = pd.to_numeric(
        df[value_column],
        errors="coerce"
    ).fillna(0)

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

    values = pd.to_numeric(
        df[value_column],
        errors="coerce"
    ).fillna(0)

    labels = df[label_column].astype(str)

    if values.sum() <= 0:
        ax.set_title(title)
        ax.text(
            0.5, 0.5,
            "No data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )
        return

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
        ax.text(
            0.5, 0.5,
            "No data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )
        return

    df["Branch"] = df["Branch"].astype(str)

    # Use numeric positions and explicitly set branch labels.
    # This prevents branch names from being replaced by 0, 1, 2...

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
        0.5,
        0.5,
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


# ==================================================
# REVENUE ANALYTICS
# ==================================================

def revenue_visualizations():

    # 1. DATE-WISE REVENUE

    date_query = """
    SELECT
        STR_TO_DATE(
            TRIM(`Date`),
            '%d-%m-%Y'
        ) AS bill_date,

        SUM(`Net amount`) AS revenue

    FROM billing_data

    WHERE STR_TO_DATE(
        TRIM(`Date`),
        '%d-%m-%Y'
    ) IS NOT NULL

    GROUP BY bill_date
    ORDER BY bill_date;
    """

    date_df = get_dataframe(
        date_query,
        "DATE-WISE REVENUE"
    )

    if not date_df.empty:

        date_df = convert_date_column(
            date_df,
            "bill_date"
        )

        date_df = convert_numeric_column(
            date_df,
            "revenue"
        )

        date_df = date_df.dropna(
            subset=["bill_date", "revenue"]
        )

    # 2. MONTH-WISE REVENUE

    month_query = """
    SELECT
        DATE_FORMAT(
            STR_TO_DATE(
                TRIM(`Date`),
                '%d-%m-%Y'
            ),
            '%Y-%m'
        ) AS bill_month,

        SUM(`Net amount`) AS revenue

    FROM billing_data

    WHERE STR_TO_DATE(
        TRIM(`Date`),
        '%d-%m-%Y'
    ) IS NOT NULL

    GROUP BY bill_month
    ORDER BY bill_month;
    """

    month_df = get_dataframe(
        month_query,
        "MONTH-WISE REVENUE"
    )

    if not month_df.empty:

        month_df = convert_date_column(
            month_df,
            "bill_month",
            "%Y-%m"
        )

        month_df = convert_numeric_column(
            month_df,
            "revenue"
        )

        month_df = month_df.dropna(
            subset=["bill_month", "revenue"]
        )

    # 3. BRANCH-WISE REVENUE

    branch_query = """
    SELECT
        Branch,
        SUM(`Net amount`) AS revenue

    FROM billing_data

    GROUP BY Branch
    ORDER BY revenue DESC;
    """

    branch_df = get_dataframe(
        branch_query,
        "BRANCH-WISE REVENUE"
    )

    if not branch_df.empty:

        branch_df = convert_numeric_column(
            branch_df,
            "revenue"
        )

    # 4. SERVICE-WISE REVENUE

    service_query = """
    SELECT
        Item_r_service,
        SUM(`Net amount`) AS revenue

    FROM billing_data

    GROUP BY Item_r_service
    ORDER BY revenue DESC;
    """

    service_df = get_dataframe(
        service_query,
        "SERVICE-WISE REVENUE"
    )

    if not service_df.empty:

        service_df = combine_top_services(
            service_df,
            "revenue"
        )

    # 5. STATUS-WISE REVENUE

    status_query = """
    SELECT
        Status,
        SUM(`Net amount`) AS revenue

    FROM billing_data

    GROUP BY Status;
    """

    status_df = get_dataframe(
        status_query,
        "STATUS-WISE REVENUE"
    )

    if not status_df.empty:

        status_df = convert_numeric_column(
            status_df,
            "revenue"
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

    return fig


# ==================================================
# BILL COUNT ANALYTICS
# ==================================================

def bill_count_visualizations():

    # 1. DATE-WISE BILL COUNT

    date_query = """
    SELECT
        STR_TO_DATE(
            TRIM(`Date`),
            '%d-%m-%Y'
        ) AS bill_date,

        COUNT(DISTINCT `Bill Number`) AS total_bills

    FROM billing_data

    WHERE STR_TO_DATE(
        TRIM(`Date`),
        '%d-%m-%Y'
    ) IS NOT NULL

    GROUP BY bill_date
    ORDER BY bill_date;
    """

    date_df = get_dataframe(
        date_query,
        "DATE-WISE BILL COUNT"
    )

    if not date_df.empty:

        date_df = convert_date_column(
            date_df,
            "bill_date"
        )

        date_df = convert_numeric_column(
            date_df,
            "total_bills"
        )

        date_df = date_df.dropna(
            subset=["bill_date", "total_bills"]
        )

    # 2. MONTH-WISE BILL COUNT

    month_query = """
    SELECT
        DATE_FORMAT(
            STR_TO_DATE(
                TRIM(`Date`),
                '%d-%m-%Y'
            ),
            '%Y-%m'
        ) AS bill_month,

        COUNT(DISTINCT `Bill Number`) AS total_bills

    FROM billing_data

    WHERE STR_TO_DATE(
        TRIM(`Date`),
        '%d-%m-%Y'
    ) IS NOT NULL

    GROUP BY bill_month
    ORDER BY bill_month;
    """

    month_df = get_dataframe(
        month_query,
        "MONTH-WISE BILL COUNT"
    )

    if not month_df.empty:

        month_df = convert_date_column(
            month_df,
            "bill_month",
            "%Y-%m"
        )

        month_df = convert_numeric_column(
            month_df,
            "total_bills"
        )

        month_df = month_df.dropna(
            subset=["bill_month", "total_bills"]
        )

    # 3. BRANCH-WISE BILL COUNT

    branch_query = """
    SELECT
        Branch,
        COUNT(DISTINCT `Bill Number`) AS total_bills

    FROM billing_data

    GROUP BY Branch
    ORDER BY total_bills DESC;
    """

    branch_df = get_dataframe(
        branch_query,
        "BRANCH-WISE BILL COUNT"
    )

    if not branch_df.empty:

        branch_df = convert_numeric_column(
            branch_df,
            "total_bills"
        )

    # 4. STATUS-WISE BILL COUNT

    status_query = """
    SELECT
        Status,
        COUNT(DISTINCT `Bill Number`) AS total_bills

    FROM billing_data

    GROUP BY Status;
    """

    status_df = get_dataframe(
        status_query,
        "STATUS-WISE BILL COUNT"
    )

    if not status_df.empty:

        status_df = convert_numeric_column(
            status_df,
            "total_bills"
        )

    # 5. SERVICE-WISE BILL COUNT

    service_query = """
    SELECT
        Item_r_service,
        COUNT(DISTINCT `Bill Number`) AS total_bills

    FROM billing_data

    GROUP BY Item_r_service
    ORDER BY total_bills DESC;
    """

    service_df = get_dataframe(
        service_query,
        "SERVICE-WISE BILL COUNT"
    )

    if not service_df.empty:

        service_df = combine_top_services(
            service_df,
            "total_bills"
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

    return fig


# ==================================================
# MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    print("Generating Revenue Analytics...")

    revenue_fig = revenue_visualizations()

    print("Generating Bill Count Analytics...")

    bill_fig = bill_count_visualizations()

    print("Both dashboards are ready!")

    plt.show(block=True)