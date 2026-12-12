
import json
import urllib.request
import urllib.error
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "json" / "mail.json"

with open(CONFIG_FILE, "r", encoding="utf-8") as file:
    config = json.load(file)

api_key = config["brevo_api_key"]
sender_email = config["sender_email"]
receiver_email = config["receiver_email"]

url = "https://api.brevo.com/v3/smtp/email"

payload = {
    "sender": {
        "name": "Billing Analytics",
        "email": sender_email
    },
    "to": [
        {"email": receiver_email}
    ],
    "subject": "Brevo API Test",
    "htmlContent": "<h2>Brevo API is working!</h2><p>Test email from Billing Analytics.</p>"
}

data = json.dumps(payload).encode("utf-8")

request = urllib.request.Request(
    url,
    data=data,
    headers={
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        print("SUCCESS!")
        print("HTTP Status:", response.status)
        print("Brevo Response:", response.read().decode("utf-8"))

except urllib.error.HTTPError as error:
    print("BREVO API ERROR")
    print("HTTP Status:", error.code)
    print("Details:", error.read().decode("utf-8"))

except Exception as error:
    print("CONNECTION ERROR:", error)
