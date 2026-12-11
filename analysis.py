
import logging
import traceback

from datetime import datetime
from pathlib import Path

from py_files.date_wise_revenue import date_wise_revenue
from py_files.branch_wise_revenue import branch_wise_revenue
from py_files.highest_sales_return import highest_sales_return
from py_files.total_bill_count import total_bill_count
from py_files.branch_wise_bill_count import branch_wise_bill_count
from py_files.month_wise_bill_count import month_wise_bill_count
from py_files.status_wise_bill_count import status_wise_bill_count
from py_files.date_wise_bill_count import date_wise_bill_count

from py_files.common_utils import (
    send_success_email,
    send_error_email,
    run_analysis_step,
    EXECUTION_DETAILS
)


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "log"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "billing_execution.log"


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
    force=True
)


# ==================================================
# MAIN FUNCTION
# ==================================================

def main():

    start_time = datetime.now()

    logging.info(
        "Billing Analytics execution started."
    )

    # Clear previous execution details
    EXECUTION_DETAILS.clear()

    # List of analysis modules
    modules = [

        ("date_wise_revenue.py", date_wise_revenue),

        ("branch_wise_revenue.py", branch_wise_revenue),

        ("highest_sales_return.py", highest_sales_return),

        ("total_bill_count.py", total_bill_count),

        ("branch_wise_bill_count.py", branch_wise_bill_count),

        ("month_wise_bill_count.py", month_wise_bill_count),

        ("status_wise_bill_count.py", status_wise_bill_count),

        ("date_wise_bill_count.py", date_wise_bill_count)

    ]

    try:

        print("\nBilling Analytics Started")

        # Execute modules one by one
        for module_name, module_function in modules:

            print(f"\nRunning: {module_name}")

            run_analysis_step(
                module_name,
                module_function
            )

        end_time = datetime.now()

        logging.info(
            "All billing analytics modules completed successfully."
        )

        print("\nBilling Analytics Completed Successfully")

        # Send success email
        try:

            send_success_email(
                start_time=start_time,
                end_time=end_time
            )

        except Exception as email_error:

            logging.exception(
                "Success email could not be sent."
            )

            print(
                "Success email sending failed:",
                email_error
            )

    except Exception as error:

        end_time = datetime.now()

        error_details = traceback.format_exc()

        logging.exception(
            "Billing Analytics execution failed."
        )

        print(
            "\nBilling Analytics Failed:",
            error
        )

        # Send runtime error email
        try:

            send_error_email(
                start_time=start_time,
                end_time=end_time,
                error=error,
                error_traceback=error_details
            )

        except Exception as email_error:

            logging.exception(
                "Error email could not be sent."
            )

            print(
                "Error email sending failed:",
                email_error
            )

        raise


# ==================================================
# PROGRAM EXECUTION
# ==================================================

if __name__ == "__main__":

    main()
