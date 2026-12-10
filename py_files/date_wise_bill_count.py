
import pandas as pd
from py_files.common_utils import load_billing_data, print_table


def date_wise_bill_count():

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

    # DATE-WISE AND BRANCH-WISE BILL COUNT
    daily_branch_bills = (
        df.groupby(["Date", "Branch"])["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
    )

    # TOP 10 BILL COUNT
    top_10 = (
        daily_branch_bills
        .sort_values(
            by=["total_bills", "Date", "Branch"],
            ascending=[False, True, True]
        )
        .head(10)
        .copy()
    )

    top_10["bill_rank"] = (
        top_10["total_bills"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    print_table(
        "TOP 10 DATE-WISE BILL COUNT BY BRANCH",
        top_10
    )

    # BOTTOM 10 BILL COUNT
    bottom_10 = (
        daily_branch_bills
        .sort_values(
            by=["total_bills", "Date", "Branch"],
            ascending=[True, True, True]
        )
        .head(10)
        .copy()
    )

    bottom_10["bill_rank"] = (
        bottom_10["total_bills"]
        .rank(method="dense", ascending=True)
        .astype(int)
    )

    print_table(
        "BOTTOM 10 DATE-WISE BILL COUNT BY BRANCH",
        bottom_10
    )


if __name__ == "__main__":
    date_wise_bill_count()
