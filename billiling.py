
import pandas as pd
import random
import calendar
from datetime import date

# Reproducible random data
random.seed(42)

# Monthly row counts (Total = 6000)
monthly_row_counts = {
    (2025, 4): 400,
    (2025, 5): 430,
    (2025, 6): 450,
    (2025, 7): 420,
    (2025, 8): 480,
    (2025, 9): 450,
    (2025, 10): 500,
    (2025, 11): 460,
    (2025, 12): 500,
    (2026, 1): 450,
    (2026, 2): 480,
    (2026, 3): 500,
    (2026, 4): 480
}

# Hospital branches
branches = [
    "Chennai",
    "Coimbatore",
    "Madurai",
    "Trichy",
    "Salem",
    "Pune",
    "Mumbai",
    "Bangalore",
    "Kochi"
]

# Eye hospital treatments, tests, equipment and products
services = {
    "Eye Consultation": (300, 800),
    "Follow-up Consultation": (200, 500),
    "Cataract Surgery": (20000, 45000),
    "LASIK Surgery": (25000, 60000),
    "Retina Surgery": (30000, 75000),
    "Glaucoma Treatment": (5000, 20000),
    "OCT Scan": (1500, 3500),
    "Retina Scan": (1000, 2500),
    "Eye Pressure Test": (300, 800),
    "Visual Field Test": (800, 1800),
    "Fundus Photography": (1000, 2000),
    "Intraocular Lens (IOL)": (4000, 15000),
    "Surgical Kit": (1500, 5000),
    "Eye Patches": (100, 300),
    "Sterile Eye Drops": (150, 600),
    "Contact Lens": (500, 2500),
    "Spectacle Frame": (500, 3000),
    "Prescription Lens": (800, 4000),
    "Sunglasses": (700, 3500),
    "Reading Glasses": (500, 2500)
}

# statuses
statuses = [
    "Sales",
    "Sales Returned"
]

# Random number of services per bill
# 1, 2, 3, 4 or 5 rows
bill_row_counts = [1, 2, 3, 4, 5]
bill_row_weights = [20, 35, 25, 15, 5]

rows = []

record_id = 1
bill_id = 1

# Generate data month by month
for (year, month), row_count in monthly_row_counts.items():

    last_day = calendar.monthrange(year, month)[1]

    remaining_rows = row_count

    while remaining_rows > 0:

        # Random number of rows for this bill
        item_count = random.choices(
            bill_row_counts,
            weights=bill_row_weights,
            k=1
        )[0]

        # Ensure monthly row limit is not exceeded
        item_count = min(item_count, remaining_rows)

        # Random bill date
        bill_date = date(
            year,
            month,
            random.randint(1, last_day)
        )

        bill_number = f"BILL-{bill_id:05d}"

        branch = random.choice(branches)

        # Select different services for the same bill
        selected_services = random.sample(
            list(services.keys()),
            item_count
        )

        bill_items = []

        for service in selected_services:

            min_price, max_price = services[service]

            # Quantity rules
            if (
                "Surgery" in service
                or "Test" in service
                or "Scan" in service
            ):
                quantity = 1
            else:
                quantity = random.randint(1, 2)

            unit_price = random.randint(
                min_price,
                max_price
            )

            net_amount = quantity * unit_price

            bill_items.append({
                "Id": record_id,
                "Date": bill_date.strftime("%d-%m-%Y"),
                "Bill Number": bill_number,
                "Bill Id": bill_id,
                "Branch": branch,
                "Net amount": net_amount,
                "Item quantity": quantity,
                "Item_r_service": service
            })

            record_id += 1

        # Calculate total bill amount
        total_amount = sum(
            item["Net amount"]
            for item in bill_items
        )

        # One payment status per bill
        status = random.choices(
            statuses,
            weights=[85, 15],
            k=1
        )[0]

        # Add bill items to dataset
        for item in bill_items:

            item["Total amount"] = total_amount
            item["Status"] = status

            rows.append(item)

        bill_id += 1
        remaining_rows -= item_count


# Original column names and order
columns = [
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

# Create DataFrame
df = pd.DataFrame(rows, columns=columns)

# Save CSV
df.to_csv("billing_data.csv", index=False)

# -----------------------------
# DATA VALIDATION
# -----------------------------

print("\nEye Hospital Billing Dataset Generated Successfully!")

print("\nTotal rows:", len(df))

print(
    "Unique bills:",
    df["Bill Number"].nunique()
)

print(
    "Unique records:",
    df["Id"].nunique()
)

print("\nDate range:")

dates = pd.to_datetime(
    df["Date"],
    format="%d-%m-%Y"
)

print(dates.min().strftime("%d-%m-%Y"))
print(dates.max().strftime("%d-%m-%Y"))

# Monthly row count
df["Month"] = dates.dt.strftime("%B %Y")

print("\nMonthly row count:")

print(
    df.groupby("Month").size()
)

# Rows per bill
print("\nRows per bill distribution:")

print(
    df.groupby("Bill Number")
    .size()
    .value_counts()
    .sort_index()
)

# Branch-wise bill count
print("\nBranch-wise bill count:")

print(
    df.groupby("Branch")["Bill Number"]
    .nunique()
    .sort_values(ascending=False)
)

# Service-wise revenue
print("\nService-wise revenue:")

print(
    df.groupby("Item_r_service")["Net amount"]
    .sum()
    .sort_values(ascending=False)
)

# Payment status distribution
print("\nPayment status distribution:")

print(
    df.groupby("Status")["Bill Number"]
    .nunique()
)

# Dataset preview
print("\nDataset preview:")

print(df.head())

# Final validation
assert len(df) == 6000
assert df["Id"].nunique() == 6000
assert df["Bill Number"].notna().all()

print("\nAll validation checks passed!")
