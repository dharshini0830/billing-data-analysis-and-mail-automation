
import json
import mysql.connector
from tabulate import tabulate


# 1. Database connection
def get_connection():

    with open("config.json", "r") as file:
        config = json.load(file)

    connection = mysql.connector.connect(**config)

    return connection


# 2. Execute SQL query and fetch results
def fetch_query_results(query):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query)

        results = cursor.fetchall()

        headers = [
            column[0] for column in cursor.description
        ]

        return headers, results

    finally:
        cursor.close()
        connection.close()


# 3. Display results in table format
def print_table(title, headers, results):

    print("\n" + title)
    print("=" * len(title))

    if results:
        print(
            tabulate(
                results,
                headers=headers,
                tablefmt="simple"
            )
        )
    else:
        print("No records found.")


# 4. Display number of records
def print_record_count(results):

    print("\nTotal records:", len(results))
