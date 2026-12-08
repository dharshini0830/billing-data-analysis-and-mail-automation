
from common_utils import fetch_query_results, print_table


def date_wise_highest_revenue():

    # TOP 10 DATE-WISE REVENUE
    top_query = """
    SELECT
        `Date`,
        Branch,
        SUM(`Net amount`) AS net_revenue,
        DENSE_RANK() OVER (
            ORDER BY SUM(`Net amount`) DESC
        ) AS revenue_rank
    FROM billing_data
    WHERE Status = 'Sales'
    GROUP BY `Date`, Branch
    ORDER BY net_revenue DESC
    LIMIT 10;
    """

    headers, results = fetch_query_results(top_query)

    print_table(
        "TOP 10 DATE-WISE HIGHEST REVENUE",
        headers,
        results
    )

    # BOTTOM 10 DATE-WISE REVENUE
    bottom_query = """
    SELECT
        `Date`,
        Branch,
        SUM(`Net amount`) AS net_revenue,
        DENSE_RANK() OVER (
            ORDER BY SUM(`Net amount`) ASC
        ) AS revenue_rank
    FROM billing_data
    WHERE Status = 'Sales'
    GROUP BY `Date`, Branch
    ORDER BY net_revenue ASC
    LIMIT 10;
    """

    headers, results = fetch_query_results(bottom_query)

    print_table(
        "BOTTOM 10 DATE-WISE LOWEST REVENUE",
        headers,
        results
    )


if __name__ == "__main__":
    date_wise_highest_revenue()
