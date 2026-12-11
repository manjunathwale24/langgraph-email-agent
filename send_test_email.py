import os
import smtplib
import sys
from email.message import EmailMessage

MAIL_USER = os.environ.get("MAIL_USER", "jordane.reichert@ethereal.email")
MAIL_PASS = os.environ.get("MAIL_PASS", "")
CUSTOMER_EMAIL = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CUSTOMER_EMAIL", "jane.doe@example.com")

msg = EmailMessage()
msg["From"] = CUSTOMER_EMAIL
msg["To"] = MAIL_USER
msg["Subject"] = "Refund Request"
msg.set_content("I bought this 10 days ago and used 500 API calls. Can I get a refund?")

with smtplib.SMTP("smtp.ethereal.email", 587) as smtp:
    smtp.starttls()
    smtp.login(MAIL_USER, MAIL_PASS)
    smtp.send_message(msg)

print(f"Sent test email from {CUSTOMER_EMAIL} to {MAIL_USER}!")
