import email as email_lib
import imaplib
import os
import smtplib
from email.message import EmailMessage
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("custom-mail-mcp")

IMAP_HOST = os.environ.get("IMAP_HOST", "imap.ethereal.email")
IMAP_PORT = int(os.environ.get("IMAP_PORT", "993"))
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.ethereal.email")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
MAIL_USER = os.environ.get("MAIL_USER", "")
MAIL_PASS = os.environ.get("MAIL_PASS", "")


@mcp.tool()
def fetch_emails(query: str = "UNSEEN") -> list[dict]:
    """Fetch emails via IMAP matching the given IMAP search query (default: UNSEEN)."""
    results = []
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT) as imap:
        imap.login(MAIL_USER, MAIL_PASS)
        imap.select("INBOX")
        _, msg_nums = imap.search(None, query)
        for num in msg_nums[0].split():
            _, data = imap.fetch(num, "(RFC822)")
            msg = email_lib.message_from_bytes(data[0][1])
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode(errors="ignore")
                        break
            else:
                body = msg.get_payload(decode=True).decode(errors="ignore")

            results.append({
                "id": num.decode(),
                "sender": msg.get("From", ""),
                "subject": msg.get("Subject", ""),
                "body": body,
            })
    return results


@mcp.tool()
def send_email(to: str, subject: str, body: str) -> dict:
    """Send an email via SMTP."""
    msg = EmailMessage()
    msg["From"] = MAIL_USER
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(MAIL_USER, MAIL_PASS)
        smtp.send_message(msg)

    return {"status": "sent", "to": to, "subject": subject}


@mcp.tool()
def mark_as_read(email_id: str) -> dict:
    """Mark an email as read (Seen) via IMAP."""
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT) as imap:
        imap.login(MAIL_USER, MAIL_PASS)
        imap.select("INBOX")
        imap.store(email_id.encode(), "+FLAGS", "\\Seen")
    return {"id": email_id, "status": "read"}


if __name__ == "__main__":
    mcp.run(transport="stdio")
