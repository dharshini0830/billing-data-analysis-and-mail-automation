
from py_files.common_utils import load_billing_data, print_table


def branch_wise_revenue():

    # LOAD BILLING DATA
    df = load_billing_data()

    # FILTER SALES RECORDS
    sales_df = df[df["Status"] == "Sales"].copy()

    # BRANCH-WISE REVENUE
    branch_revenue = (
        sales_df.groupby("Branch")["Net amount"]
        .sum()
        .reset_index(name="net_revenue")
    )

    # TOP 10 BRANCH-WISE REVENUE
    top_10 = (
        branch_revenue
        .sort_values(by="net_revenue", ascending=False)
        .head(10)
        .copy()
    )

    top_10["revenue_rank"] = (
        top_10["net_revenue"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    print_table(
        "TOP 10 BRANCH-WISE REVENUE",
        top_10
    )

    # BOTTOM 10 BRANCH-WISE REVENUE
    bottom_10 = (
        branch_revenue
        .sort_values(by="net_revenue", ascending=True)
        .head(10)
        .copy()
    )

    bottom_10["revenue_rank"] = (
        bottom_10["net_revenue"]
        .rank(method="dense", ascending=True)
        .astype(int)
    )

    print_table(
        "BOTTOM 10 BRANCH-WISE REVENUE",
        bottom_10
    )


if __name__ == "__main__":
    branch_wise_revenue()
