
import matplotlib.pyplot as plt
from py_files.common_utils import fetch_query_results


# 1. DATE-WISE REVENUE - LINE CHART
def date_wise_chart():

    query = """
    SELECT
        `Date`,
        SUM(`Net amount`) AS revenue
    FROM billing_data
    WHERE Status = 'Sales'
    GROUP BY `Date`
    ORDER BY STR_TO_DATE(`Date`, '%d-%m-%Y');
    """

    headers, results = fetch_query_results(query)

    dates = [row[0] for row in results]
    revenue = [float(row[1]) for row in results]

    plt.figure(figsize=(12, 5))
    plt.plot(dates, revenue, marker="o", color="green")
    plt.title("Date-wise Revenue Trend")
    plt.xlabel("Date")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.show()


# 2. BRANCH-WISE REVENUE - HORIZONTAL BAR CHART
def branch_wise_chart():

    query = """
    SELECT
        Branch,
        SUM(`Net amount`) AS revenue
    FROM billing_data
    WHERE Status = 'Sales'
    GROUP BY Branch
    ORDER BY revenue DESC;
    """

    headers, results = fetch_query_results(query)

    branches = [row[0] for row in results]
    revenue = [float(row[1]) for row in results]

    plt.figure(figsize=(10, 6))
    plt.barh(branches[::-1], revenue[::-1], color="royalblue")
    plt.title("Branch-wise Revenue")
    plt.xlabel("Revenue")
    plt.ylabel("Branch")
    plt.tight_layout()
    plt.show()


# 3. BRANCH-WISE SALES RETURNS - PIE CHART
def sales_return_chart():

    query = """
    SELECT
        Branch,
        SUM(`Net amount`) AS returned_amount
    FROM billing_data
    WHERE Status = 'Sales Returned'
    GROUP BY Branch
    ORDER BY returned_amount DESC;
    """

    headers, results = fetch_query_results(query)

    branches = [row[0] for row in results]
    returned_amount = [float(row[1]) for row in results]

    plt.figure(figsize=(8, 8))
    plt.pie(
        returned_amount,
        labels=branches,
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Distribution of Sales Returns by Branch")
    plt.tight_layout()
    plt.show()


# 4. BILL VALUE DISTRIBUTION - SCATTER PLOT
def bill_value_chart():

    query = """
    SELECT
        `Bill Number`,
        MAX(`Total amount`) AS bill_amount
    FROM billing_data
    GROUP BY `Bill Number`
    ORDER BY `Bill Number`;
    """

    headers, results = fetch_query_results(query)

    bill_numbers = [str(row[0]) for row in results]
    bill_amounts = [float(row[1]) for row in results]

    plt.figure(figsize=(12, 5))
    plt.scatter(
        range(len(bill_amounts)),
        bill_amounts,
        color="darkorange",
        alpha=0.7
    )
    plt.title("Bill Value Distribution")
    plt.xlabel("Bill Index")
    plt.ylabel("Bill Amount")
    plt.tight_layout()
    plt.show()


# MAIN FUNCTION
def main():

    date_wise_chart()
    branch_wise_chart()
    sales_return_chart()
    bill_value_chart()


if __name__ == "__main__":
    main()
