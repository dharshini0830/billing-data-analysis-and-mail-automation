
import pandas as pd
from py_files.common_utils import load_billing_data, print_table


def date_wise_revenue():

    # LOAD BILLING DATA
    df = load_billing_data()

    # CONVERT DATE COLUMN
    df["Date"] = pd.to_datetime(
        df["Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    # REMOVE INVALID DATES
    df = df.dropna(subset=["Date"])

    # FILTER SALES RECORDS
    sales_df = df[df["Status"] == "Sales"].copy()

    # DATE-WISE AND BRANCH-WISE REVENUE
    daily_branch_revenue = (
        sales_df.groupby(["Date", "Branch"])["Net amount"]
        .sum()
        .reset_index(name="net_revenue")
    )

    # TOP 10 DATE-WISE REVENUE
    top_10 = (
        daily_branch_revenue
        .sort_values(
            by=["net_revenue", "Date", "Branch"],
            ascending=[False, True, True]
        )
        .head(10)
        .copy()
    )

    top_10["revenue_rank"] = (
        top_10["net_revenue"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    print_table(
        "TOP 10 DATE-WISE HIGHEST REVENUE",
        top_10
    )

    # BOTTOM 10 DATE-WISE REVENUE
    bottom_10 = (
        daily_branch_revenue
        .sort_values(
            by=["net_revenue", "Date", "Branch"],
            ascending=[True, True, True]
        )
        .head(10)
        .copy()
    )

    bottom_10["revenue_rank"] = (
        bottom_10["net_revenue"]
        .rank(method="dense", ascending=True)
        .astype(int)
    )

    print_table(
        "BOTTOM 10 DATE-WISE LOWEST REVENUE",
        bottom_10
    )


if __name__ == "__main__":
    date_wise_revenue()
