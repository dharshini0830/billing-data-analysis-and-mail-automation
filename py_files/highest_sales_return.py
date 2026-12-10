
from py_files.common_utils import load_billing_data, print_table


def highest_sales_return():

    # LOAD BILLING DATA
    df = load_billing_data()

    # BRANCH-WISE UNIQUE BILL COUNT
    branch_bill_count = (
        df.groupby("Branch")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
    )

    # TOP 10
    top_10 = (
        branch_bill_count
        .sort_values(by="total_bills", ascending=False)
        .head(10)
        .copy()
    )

    top_10["bill_rank"] = (
        top_10["total_bills"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    print_table(
        "TOP 10 BRANCHES WITH HIGHEST BILL COUNT",
        top_10
    )

    # BOTTOM 10
    bottom_10 = (
        branch_bill_count
        .sort_values(by="total_bills", ascending=True)
        .head(10)
        .copy()
    )

    bottom_10["bill_rank"] = (
        bottom_10["total_bills"]
        .rank(method="dense", ascending=True)
        .astype(int)
    )

    print_table(
        "BOTTOM 10 BRANCHES WITH LOWEST BILL COUNT",
        bottom_10
    )


if __name__ == "__main__":
    highest_sales_return()
