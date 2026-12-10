
import pandas as pd
from py_files.common_utils import load_billing_data, print_table


def month_wise_bill_count():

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

    # EXTRACT MONTH
    df["Month"] = df["Date"].dt.to_period("M")

    # MONTH-WISE BILL COUNT
    monthly_bill_count = (
        df.groupby("Month")["Bill Number"]
        .nunique()
        .reset_index(name="total_bills")
        .sort_values(by="Month")
    )

    monthly_bill_count["Month"] = (
        monthly_bill_count["Month"].dt.strftime("%b %Y")
    )

    print_table(
        "MONTH-WISE BILL COUNT",
        monthly_bill_count
    )


if __name__ == "__main__":
    month_wise_bill_count()
