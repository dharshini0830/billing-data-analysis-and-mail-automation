
from py_files.common_utils import load_billing_data, print_table


def branch_wise_bill_count():

    # LOAD BILLING DATA
    df = load_billing_data()

    # BRANCH-WISE UNIQUE BILL COUNT
    branch_bill_count = (
        df.groupby("Branch")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values(
            by="total_bills",
            ascending=False
        )
        .reset_index(drop=True)
    )

    print_table(
        "BRANCH-WISE BILL COUNT",
        branch_bill_count
    )


if __name__ == "__main__":
    branch_wise_bill_count()
