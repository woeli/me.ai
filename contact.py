"""Send contact-form submissions to Eliott by email over SMTP.

Configuration (in .env locally, or in Streamlit Cloud secrets):
    SMTP_HOST       default: smtp.gmail.com
    SMTP_PORT       default: 465 (SSL); use 587 for STARTTLS
    SMTP_USER       login of the sending mailbox
    SMTP_PASSWORD   its password (for Gmail/Google Workspace: an App Password)
    CONTACT_TO      where messages are delivered (defaults to SMTP_USER)
"""

import os
import re
import smtplib
import ssl
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_configured() -> bool:
    return bool(os.getenv("SMTP_USER") and os.getenv("SMTP_PASSWORD"))


def is_valid_email(address: str) -> bool:
    return bool(EMAIL_RE.match(address.strip()))


def send_contact_email(name: str, email: str, message: str) -> None:
    """Send the visitor's message. Raises on failure."""
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "465"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]
    to_addr = os.getenv("CONTACT_TO", user)

    # Strip newlines so visitor input can't inject extra headers.
    clean_name = " ".join(name.split())[:100]
    clean_email = email.strip()

    msg = EmailMessage()
    msg["Subject"] = f"[me.ia] New message from {clean_name}"
    msg["From"] = user
    msg["To"] = to_addr
    msg["Reply-To"] = clean_email
    msg.set_content(
        f"Name: {clean_name}\nEmail: {clean_email}\n\n{message.strip()}\n\n"
        "— Sent from the contact form on eliott-wolf.streamlit.app"
    )

    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
            server.login(user, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls(context=context)
            server.login(user, password)
            server.send_message(msg)
