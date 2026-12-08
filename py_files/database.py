import mysql.connector
import pandas as pd

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Start123$",
        database="billing_analytics"
    )

    return connection

def get_billing_data():
    connection = get_connection()

    query = "SELECT * FROM billing_data"

    df = pd.read_sql(query, connection)

    connection.close()

    return df

if __name__ == "__main__":
    df = get_billing_data()

    print(df.head())
    print("Total records:", len(df))