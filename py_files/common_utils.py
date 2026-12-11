from pathlib import Path
import os
import pandas as pd
from tabulate import tabulate
import json
import smtplib
import traceback
import logging

from datetime import datetime
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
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
# LOAD EMAIL CONFIGURATION
# ==================================================

def load_mail_config():

    sender_email = os.getenv("SENDER_EMAIL")
    app_password = os.getenv("APP_PASSWORD")
    receiver_email = os.getenv("RECEIVER_EMAIL")

    # Render environment variables
    if all([sender_email, app_password, receiver_email]):

        return {
            "sender_email": sender_email,
            "app_password": app_password,
            "receiver_email": receiver_email
        }

    # Local mail.json fallback
    if MAIL_CONFIG.exists():

        with open(MAIL_CONFIG, "r", encoding="utf-8") as file:
            config = json.load(file)

        return config

    raise FileNotFoundError(
        "Email configuration not found. Configure "
        "SENDER_EMAIL, APP_PASSWORD and RECEIVER_EMAIL "
        "environment variables or provide json/mail.json."
    )


# ==================================================
# SEND EMAIL
# ==================================================

def send_email(subject, html_content):

    config = load_mail_config()

    sender_email = config["sender_email"]
    app_password = config["app_password"]
    receiver_email = config["receiver_email"]

    message = MIMEMultipart("alternative")

    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = receiver_email

    html_part = MIMEText(html_content, "html")
    message.attach(html_part)

    try:

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(sender_email, app_password)

            server.sendmail(
                sender_email,
                receiver_email,
                message.as_string()
            )

        logging.info("Email sent successfully.")

        return True

    except (smtplib.SMTPException, OSError) as error:

        logging.error("Email sending failed: %s", error)

        print(f"Email sending failed: {error}")

        return False


# ==================================================
# EXECUTION TIME
# ==================================================

def get_execution_time(start_time):

    end_time = datetime.now()

    duration = end_time - start_time

    return str(duration)


# ==================================================
# HTML EMAIL TEMPLATE
# ==================================================

def create_html_email(title, message, details=None):

    details_html = ""

    if details:

        details_html = f"""
        <div style="
            background-color:#f4f4f4;
            padding:15px;
            border-radius:8px;
            margin-top:15px;
        ">
            {details}
        </div>
        """

    html_content = f"""
    <html>
    <body style="
        font-family:Arial,sans-serif;
        background-color:#f5f5f5;
        padding:20px;
    ">

        <div style="
            max-width:650px;
            margin:auto;
            background:white;
            padding:25px;
            border-radius:10px;
        ">

            <h2 style="color:#2c3e50;">
                {escape(str(title))}
            </h2>

            <p style="font-size:15px;color:#333;">
                {message}
            </p>

            {details_html}

            <hr style="margin-top:25px;">

            <p style="font-size:12px;color:#888;">
                Automated Billing Analytics System
            </p>

        </div>

    </body>
    </html>
    """

    return html_content


# ==================================================
# EXECUTION REPORT
# ==================================================

def create_execution_report(results):

    rows = []

    for module, status in results.items():

        rows.append([module, status])

    table = tabulate(
        rows,
        headers=["Module", "Status"],
        tablefmt="html"
    )

    return table


# ==================================================
# SUCCESS EMAIL
# ==================================================

def send_success_email(results, execution_time):

    report = create_execution_report(results)

    details = f"""
        <p><b>Execution Time:</b> {escape(str(execution_time))}</p>

        <h3>Execution Report</h3>

        {report}
    """

    html_content = create_html_email(
        "Billing Analytics Completed Successfully",
        "The Billing Analytics process has been completed successfully.",
        details
    )

    return send_email(
        "Billing Analytics - Success Report",
        html_content
    )


# ==================================================
# ERROR EMAIL
# ==================================================

def send_error_email(error_message):

    details = f"""
        <h3>Error Details</h3>

        <pre style="
            white-space:pre-wrap;
            color:#c0392b;
        ">{escape(str(error_message))}</pre>
    """

    html_content = create_html_email(
        "Billing Analytics Failed",
        "An error occurred while executing the Billing Analytics process.",
        details
    )

    return send_email(
        "Billing Analytics - Error Report",
        html_content
    )


# ==================================================
# RUN ANALYSIS STEP
# ==================================================

def run_analysis_step(module_name, function, results):

    try:

        logging.info("Starting %s", module_name)

        function()

        results[module_name] = "SUCCESS"

        logging.info("%s completed successfully", module_name)

    except Exception as error:

        results[module_name] = "FAILED"

        logging.exception("%s failed", module_name)

        raise error