
from date_wise_revenue import date_wise_highest_revenue
from branch_wise_revenue import branch_wise_highest_revenue
from highest_sales_return import highest_sales_return


def main():

    print("\n================================")
    print("       BILLING ANALYTICS")
    print("================================")

    # 1. Date-wise revenue analysis
    date_wise_highest_revenue()

    # 2. Branch-wise revenue analysis
    branch_wise_highest_revenue()

    # 3. Highest and lowest sales returns
    highest_sales_return()


if __name__ == "__main__":
    main()
