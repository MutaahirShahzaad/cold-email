"""
Email Handler Module
Sends personalized cold emails via SMTP (Gmail) with attachment support.
"""

import smtplib
import logging
import time
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

logger = logging.getLogger(__name__)

SMTP_TIMEOUT = 60  # seconds — prevents "Connection unexpectedly closed"
MAX_RETRIES = 3


def send_email(
    smtp_server: str,
    smtp_port: int,
    sender_email: str,
    sender_password: str,
    recipient_email: str,
    subject: str,
    body: str,
    attachment_path: str = None
) -> bool:
    """
    Send an email via SMTP with optional file attachment.

    Args:
        smtp_server: SMTP server address (e.g., smtp.gmail.com).
        smtp_port: SMTP server port (e.g., 587 for TLS).
        sender_email: Sender's email address.
        sender_password: Sender's email password or app password.
        recipient_email: Recipient's email address.
        subject: Email subject line.
        body: Email body text.
        attachment_path: Optional path to a file to attach.

    Returns:
        True if the email was sent successfully, False otherwise.
    """
    if not recipient_email or not subject or not body:
        logger.error("Missing required email fields (recipient, subject, or body).")
        return False

    # Create the root message
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject

    # Create the body content (internal multipart for alternative text/html)
    body_part = MIMEMultipart("alternative")
    
    # Attach plain text body
    body_part.attach(MIMEText(body, "plain", "utf-8"))

    # Also attach an HTML version with line breaks preserved
    html_body = body.replace("\n", "<br>\n")
    html_content = f"""\
<html>
  <body style="font-family: Arial, sans-serif; font-size: 14px; color: #333;">
    <p>{html_body}</p>
  </body>
</html>"""
    body_part.attach(MIMEText(html_content, "html", "utf-8"))
    
    # Attach body_part to root message
    msg.attach(body_part)

    # Handle attachment if provided
    if attachment_path and os.path.exists(attachment_path):
        try:
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
            
            part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
            msg.attach(part)
            logger.info(f"Attachment included: {attachment_path}")
        except Exception as e:
            logger.error(f"Failed to attach file {attachment_path}: {e}")

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with smtplib.SMTP(smtp_server, smtp_port, timeout=SMTP_TIMEOUT) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, recipient_email, msg.as_string())

            logger.info(f"Email sent successfully to {recipient_email}.")
            return True

        except smtplib.SMTPAuthenticationError:
            logger.error(f"SMTP authentication failed for {sender_email}. Check app password.")
            return False
        except (smtplib.SMTPException, ConnectionError, TimeoutError, OSError) as e:
            logger.warning(f"SMTP attempt {attempt}/{MAX_RETRIES} failed for {recipient_email}: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(attempt * 5)
            else:
                return False
        except Exception as e:
            logger.error(f"Unexpected error sending email to {recipient_email}: {e}")
            return False

    return False
