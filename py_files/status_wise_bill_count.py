
from py_files.common_utils import load_billing_data, print_table


def status_wise_bill_count():

    # LOAD BILLING DATA
    df = load_billing_data()

    # STATUS-WISE UNIQUE BILL COUNT
    status_bill_count = (
        df.groupby("Status")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values(
            by="total_bills",
            ascending=False
        )
        .reset_index(drop=True)
    )

    print_table(
        "STATUS-WISE BILL COUNT",
        status_bill_count
    )


if __name__ == "__main__":
    status_wise_bill_count()
