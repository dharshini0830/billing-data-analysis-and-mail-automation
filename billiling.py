
import csv
import random
from datetime import date

# 1. Branch names
branches = [
    "Chennai",
    "Banglore",
    "Pune",
    "Coimbatore",
    "Mumbai",
    "Kochi",
    "Madurai",
    "Mysore",
    "Salem"
]

# 2. Products and services
items = [
    "RAM",
    "Processor",
    "Motherboard",
    "HDD",
    "SSD",
    "Keyboard",
    "Mouse",
    "SMPS",
    "Monitor",
    "Printer",
    "USB Cable",
    "HDMI Cable",
    "Router",
    "Network Cable",
    "Laptop Bag",
    "External Drive",
    "Ink Cartridge",
    "Graphics Card",
    "CPU Cabinet",
    "Cooling Fan",
    "Power Supply",
    "Wi-Fi Adapter",
    "Laptop Battery",
    "Computer Repair Service"
]

# 3. Billing status
statuses = [
    "Sales",
    "Sales Returned"
]

# 4. Generate 1000 records
rows = []

for bill in range(500):

    bill_number = 1001 + bill

    branch = random.choice(branches)

    amount1 = random.randrange(300, 9001, 50)
    amount2 = random.randrange(300, 9001, 50)

    total_amount = amount1 + amount2

    for item_no, net_amount in enumerate([amount1, amount2]):

        record_id = 101 + (bill * 2) + item_no

        bill_id = 5001 + (bill * 2) + item_no

        day = random.randint(1, 30)

        bill_date = date(
            2026, 11, day
        ).strftime("%d-%m-%Y")

        item = random.choice(items)

        quantity = random.randint(1, 3)

        status = random.choice(statuses)

        rows.append([
            record_id,
            bill_date,
            bill_number,
            bill_id,
            branch,
            net_amount,
            quantity,
            total_amount,
            item,
            status
        ])

# 5. Column headings
headers = [
    "Id",
    "Date",
    "Bill Number",
    "Bill Id",
    "Branch",
    "Net amount",
    "Item quantity",
    "Total amount",
    "Item_r_service",
    "Status"
]

# 6. Create CSV file
with open(
    "billing_data.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow(headers)

    writer.writerows(rows)

# 7. Display output
print("================================")
print(" BILLING DATA GENERATED SUCCESSFULLY")
print("================================")

print("Total records:", len(rows))
print("Total bills:", 500)

print(
    "Unique IDs:",
    len(set(row[0] for row in rows))
)

print(
    "Unique Bill IDs:",
    len(set(row[3] for row in rows))
)

print("Branches used:", ", ".join(branches))

print("File created: billing_data.csv")

print("================================")
