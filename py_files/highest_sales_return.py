
from common_utils import fetch_query_results, print_table


def highest_sales_return():

    # TOP 10 DATES WITH HIGHEST SALES RETURNS
    top_query = """
    SELECT
        `Date`,
        SUM(`Net amount`) AS return_amount,
        DENSE_RANK() OVER (
            ORDER BY SUM(`Net amount`) DESC
        ) AS return_rank
    FROM billing_data
    WHERE Status = 'Sales Returned'
    GROUP BY `Date`
    ORDER BY return_amount DESC
    LIMIT 10;
    """

    headers, results = fetch_query_results(top_query)

    print_table(
        "TOP 10 DATES WITH HIGHEST SALES RETURNS",
        headers,
        results
    )

    # BOTTOM 10 DATES WITH LOWEST SALES RETURNS
    bottom_query = """
    SELECT
        `Date`,
        SUM(`Net amount`) AS return_amount,
        DENSE_RANK() OVER (
            ORDER BY SUM(`Net amount`) ASC
        ) AS return_rank
    FROM billing_data
    WHERE Status = 'Sales Returned'
    GROUP BY `Date`
    ORDER BY return_amount ASC
    LIMIT 10;
    """

    headers, results = fetch_query_results(bottom_query)

    print_table(
        "BOTTOM 10 DATES WITH LOWEST SALES RETURNS",
        headers,
        results
    )


if __name__ == "__main__":
    highest_sales_return()
