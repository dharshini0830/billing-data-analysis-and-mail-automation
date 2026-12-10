import pandas as pd
from py_files.common_utils import load_billing_data, print_table


def total_bill_count():

    df = load_billing_data()

    total_bills = df["Bill Number"].nunique()

    result = pd.DataFrame({
        "total_bills": [total_bills]
    })

    print_table("TOTAL BILL COUNT", result)


if __name__ == "__main__":
    total_bill_count()