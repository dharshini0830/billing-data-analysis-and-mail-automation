from pathlib import Path
import os
import pandas as pd
import importlib
from tabulate import tabulate
import json
import traceback
import logging

from datetime import datetime
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from html import escape


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "billing_data.csv"
MAIL_CONFIG = BASE_DIR / "json" / "mail.json"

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
    encoding="utf-8"
)


# ==================================================
# EXECUTION TRACKING
# ==================================================

CURRENT_MODULE = None
EXECUTION_DETAILS = []


# ==================================================
# LOAD BILLING DATA
# ==================================================

def load_billing_data():

    global CURRENT_MODULE

    df = pd.read_csv(CSV_FILE)

    numeric_columns = [
        "Net amount",
        "Total amount",
        "Item quantity"
    ]

    for column in numeric_columns:

        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    if CURRENT_MODULE is not None:

        CURRENT_MODULE["rows_loaded"] += len(df)
        CURRENT_MODULE["load_count"] += 1

    return df


# ==================================================
# PRINT TABLE
# ==================================================

def print_table(title, dataframe):

    print("\n" + title)
    print("=" * len(title))

    if not dataframe.empty:

        print(
            tabulate(
                dataframe,
                headers="keys",
                tablefmt="simple",
                showindex=False,
                floatfmt=",.2f"
            )
        )

    else:
        print("No records found.")


# ==================================================
# PRINT RECORD COUNT
# ==================================================

def print_record_count(dataframe):

    print("\nTotal records:", len(dataframe))


# ==================================================
# LOAD EMAIL CONFIGURATION
# ==================================================

def load_mail_config():

    # 1. Streamlit Community Cloud secrets
    try:
        import streamlit as st

        brevo_api_key = st.secrets.get("BREVO_API_KEY")
        sender_email = st.secrets.get("SENDER_EMAIL")
        receiver_email = st.secrets.get("RECEIVER_EMAIL")

        if all([brevo_api_key, sender_email, receiver_email]):
            return {
                "sender_email": sender_email,
                "brevo_api_key": brevo_api_key,
                "receiver_email": receiver_email
            }

    except Exception:
        # Continue to environment variables or local JSON configuration.
        pass

    # 2. Environment variables
    sender_email = os.getenv("SENDER_EMAIL")
    brevo_api_key = os.getenv("BREVO_API_KEY")
    receiver_email = os.getenv("RECEIVER_EMAIL")

    if all([sender_email, brevo_api_key, receiver_email]):
        return {
            "sender_email": sender_email,
            "brevo_api_key": brevo_api_key,
            "receiver_email": receiver_email
        }

    # 3. Local configuration fallback
    if MAIL_CONFIG.exists():

        with open(MAIL_CONFIG, "r", encoding="utf-8") as file:
            config = json.load(file)

        required_keys = [
            "sender_email",
            "brevo_api_key",
            "receiver_email"
        ]

        if all(config.get(key) for key in required_keys):
            return config

    raise FileNotFoundError(
        "Email configuration not found. Configure "
        "BREVO_API_KEY, SENDER_EMAIL and RECEIVER_EMAIL "
        "in Streamlit Secrets/environment variables, or provide "
        "json/mail.json with brevo_api_key, sender_email and receiver_email."
    )


# ==================================================
# SEND EMAIL USING BREVO HTTPS API
# ==================================================

def send_email(subject, html_body):

    config = load_mail_config()

    sender_email = config["sender_email"]
    api_key = config["brevo_api_key"]
    receiver_email = config["receiver_email"]

    payload = {
        "sender": {
            "email": sender_email
        },
        "to": [
            {
                "email": receiver_email
            }
        ],
        "subject": subject,
        "htmlContent": html_body
    }

    request_data = json.dumps(payload).encode("utf-8")

    request = Request(
        "https://api.brevo.com/v3/smtp/email",
        data=request_data,
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )

    try:

        print("Connecting to Brevo API...")

        with urlopen(request, timeout=30) as response:
            response_data = response.read().decode("utf-8")

            result = json.loads(response_data) if response_data else {}

        print("Email sent successfully!")

        print(
            "Message ID:",
            result.get("messageId", "Not available")
        )

        logging.info(
            "Email sent successfully. Message ID: %s",
            result.get("messageId")
        )

    except HTTPError as error:

        error_details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        print("Brevo API error:", error_details)

        logging.error(
            "Brevo API error: %s",
            error_details
        )

        raise RuntimeError(
            f"Brevo API returned HTTP {error.code}: {error_details}"
        ) from error

    except URLError as error:

        print(
            "Email connection failed:",
            error.reason
        )

        logging.exception("Email connection failed.")

        raise

    except Exception as error:

        print("Email sending failed:", error)

        logging.exception("Email sending failed.")

        raise


# ==================================================
# CREATE HTML EMAIL
# ==================================================

def create_html_email(
    title,
    status,
    start_time,
    end_time,
    duration,
    details,
    status_color
):

    safe_title = escape(str(title))
    safe_status = escape(str(status))
    safe_start = escape(str(start_time))
    safe_end = escape(str(end_time))
    safe_duration = escape(str(duration))
    safe_details = escape(str(details))
    safe_color = escape(str(status_color))

    html_body = f"""
    <!DOCTYPE html>
    <html>

    <head>
        <meta charset="UTF-8">
    </head>

    <body style="
        margin:0;
        padding:20px;
        background-color:#f4f6f9;
        font-family:Arial,sans-serif;
        color:#333333;
    ">

        <div style="
            max-width:850px;
            margin:auto;
            background-color:#ffffff;
            border-radius:10px;
            overflow:hidden;
            border:1px solid #dddddd;
        ">

            <div style="
                background-color:#243447;
                color:white;
                padding:25px;
                text-align:center;
            ">

                <h2>BILLING ANALYTICS</h2>
                <p>Project Execution Report</p>

            </div>

            <div style="
                padding:18px;
                text-align:center;
                background-color:{safe_color};
                color:white;
            ">

                <h2>{safe_status}</h2>

            </div>

            <div style="padding:25px;">

                <h2>{safe_title}</h2>

                <table style="
                    width:100%;
                    border-collapse:collapse;
                ">

                    <tr>
                        <th style="padding:10px;text-align:left;background:#f1f3f5;">
                            Project Start Time
                        </th>
                        <td style="padding:10px;">
                            {safe_start}
                        </td>
                    </tr>

                    <tr>
                        <th style="padding:10px;text-align:left;background:#f1f3f5;">
                            Project End Time
                        </th>
                        <td style="padding:10px;">
                            {safe_end}
                        </td>
                    </tr>

                    <tr>
                        <th style="padding:10px;text-align:left;background:#f1f3f5;">
                            Total Execution Duration
                        </th>
                        <td style="padding:10px;">
                            {safe_duration}
                        </td>
                    </tr>

                </table>

                <div style="
                    margin-top:20px;
                    padding:15px;
                    background-color:#f4f6f9;
                    border-radius:5px;
                ">

                    <h3>Execution Information</h3>

                    <pre style="
                        white-space:pre-wrap;
                        overflow-wrap:anywhere;
                        font-family:Arial,sans-serif;
                    ">{safe_details}</pre>

                </div>

                <div id="module-report"></div>

                <p style="
                    margin-top:25px;
                    color:#777777;
                    font-size:12px;
                    text-align:center;
                ">
                    Automated email from Billing Analytics.
                </p>

            </div>

        </div>

    </body>
    </html>
    """

    return html_body


# ==================================================
# EXECUTION DURATION
# ==================================================

def get_execution_duration(start_time, end_time):

    return str(end_time - start_time)


# ==================================================
# BUILD INDIVIDUAL MODULE TABLES
# ==================================================

def build_execution_report_html():

    successful = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "SUCCESS"
    )

    failed = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "FAILED"
    )

    module_sections = ""

    for index, item in enumerate(
        EXECUTION_DETAILS,
        start=1
    ):

        status = item["status"]

        if status == "SUCCESS":

            status_color = "#198754"
            status_bg = "#e8f5e9"

        else:

            status_color = "#dc3545"
            status_bg = "#fdeaea"

        module_sections += f"""

        <div style="
            margin-top:20px;
            padding:18px;
            border:1px solid #dddddd;
            border-radius:8px;
        ">

            <h3 style="color:#243447;">
                {index}. {escape(str(item['module']))}
            </h3>

            <table style="
                width:100%;
                border-collapse:collapse;
                font-size:14px;
            ">

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        Start Time
                    </th>
                    <td style="padding:10px;">
                        {escape(str(item['start_time']))}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        End Time
                    </th>
                    <td style="padding:10px;">
                        {escape(str(item['end_time']))}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        Runtime
                    </th>
                    <td style="padding:10px;">
                        {escape(str(item['runtime']))}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        Status
                    </th>
                    <td style="
                        padding:10px;
                        color:{status_color};
                        background:{status_bg};
                        font-weight:bold;
                    ">
                        {escape(str(status))}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        Rows Loaded
                    </th>
                    <td style="padding:10px;">
                        {item['rows_loaded']}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        CSV Load Count
                    </th>
                    <td style="padding:10px;">
                        {item['load_count']}
                    </td>
                </tr>

                <tr>
                    <th style="padding:10px;text-align:left;background:#f1f3f5;">
                        Error
                    </th>
                    <td style="padding:10px;overflow-wrap:anywhere;">
                        {escape(str(item['error']))}
                    </td>
                </tr>

            </table>

        </div>

        """

    report_html = f"""

    <div style="margin-top:30px;">

        <h2 style="color:#243447;">
            Execution Summary
        </h2>

        <table style="
            width:100%;
            border-collapse:collapse;
            text-align:center;
        ">

            <tr style="background:#f1f3f5;">
                <th style="padding:12px;">Total Modules</th>
                <th style="padding:12px;color:#198754;">Successful</th>
                <th style="padding:12px;color:#dc3545;">Failed</th>
            </tr>

            <tr>
                <td style="padding:12px;">
                    {len(EXECUTION_DETAILS)}
                </td>
                <td style="padding:12px;">
                    {successful}
                </td>
                <td style="padding:12px;">
                    {failed}
                </td>
            </tr>

        </table>

        <h2 style="color:#243447;margin-top:30px;">
            Individual Module Execution Details
        </h2>

        {module_sections}

    </div>

    """

    return report_html


# ==================================================
# ADD MODULE REPORT TO EMAIL
# ==================================================

def add_report_to_email(html_body):

    report_html = build_execution_report_html()

    return html_body.replace(
        '<div id="module-report"></div>',
        report_html
    )


# ==================================================
# SEND SUCCESS EMAIL
# ==================================================

def send_success_email(start_time, end_time):

    duration = get_execution_duration(
        start_time,
        end_time
    )

    successful = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "SUCCESS"
    )

    failed = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "FAILED"
    )

    details = (
        f"Total Modules: {len(EXECUTION_DETAILS)}\n"
        f"Successful Modules: {successful}\n"
        f"Failed Modules: {failed}\n\n"
        "All billing analytics modules completed successfully."
    )

    html_body = create_html_email(
        title="Project Execution Completed",
        status="SUCCESS",
        start_time=start_time,
        end_time=end_time,
        duration=duration,
        details=details,
        status_color="#198754"
    )

    html_body = add_report_to_email(html_body)

    send_email(
        subject="Billing Analytics - Success",
        html_body=html_body
    )


# ==================================================
# SEND ERROR EMAIL
# ==================================================

def send_error_email(
    start_time,
    end_time,
    error,
    error_traceback=None
):

    duration = get_execution_duration(
        start_time,
        end_time
    )

    if error_traceback is None:

        error_traceback = traceback.format_exc()

    if (
        not error_traceback
        or error_traceback.strip() == "NoneType: None"
    ):

        error_traceback = str(error)

    successful = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "SUCCESS"
    )

    failed = sum(
        1 for item in EXECUTION_DETAILS
        if item["status"] == "FAILED"
    )

    details = (
        f"Error Message:\n{error}\n\n"
        f"Successful Modules: {successful}\n"
        f"Failed Modules: {failed}\n\n"
        f"Full Traceback:\n{error_traceback}"
    )

    html_body = create_html_email(
        title="Project Execution Failed",
        status="RUNTIME ERROR",
        start_time=start_time,
        end_time=end_time,
        duration=duration,
        details=details,
        status_color="#dc3545"
    )

    html_body = add_report_to_email(html_body)

    send_email(
        subject="Billing Analytics - Runtime Error",
        html_body=html_body
    )


# ==================================================
# RUN INDIVIDUAL ANALYSIS MODULE
# ==================================================

def run_analysis_step(module_name, function):

    global CURRENT_MODULE

    start_time = datetime.now()

    module_details = {
        "module": module_name,
        "start_time": start_time,
        "end_time": None,
        "runtime": None,
        "status": "RUNNING",
        "rows_loaded": 0,
        "load_count": 0,
        "error": "No error"
    }

    EXECUTION_DETAILS.append(module_details)

    CURRENT_MODULE = module_details

    logging.info(
        "Started module: %s",
        module_name
    )

    try:

        function()

        module_details["status"] = "SUCCESS"

        logging.info(
            "Completed module: %s",
            module_name
        )

    except Exception as error:

        module_details["status"] = "FAILED"
        module_details["error"] = str(error)

        logging.exception(
            "Module failed: %s",
            module_name
        )

        raise

    finally:

        end_time = datetime.now()

        module_details["end_time"] = end_time

        module_details["runtime"] = str(
            end_time - start_time
        )

        CURRENT_MODULE = None

        logging.info(
            "Module: %s | Status: %s | Rows loaded: %s | Runtime: %s",
            module_name,
            module_details["status"],
            module_details["rows_loaded"],
            module_details["runtime"]
        )