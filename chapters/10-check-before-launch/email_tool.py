# Chapter 10: the Chapter 7 email tool. Only approved domains get mail.
import os
import smtplib
from email.message import EmailMessage

from langchain.tools import tool


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email. Use when the user asks you to
    email a report or share findings with someone.

    Args:
        to: recipient email address
        subject: email subject line
        body: email body text
    """
    allowed = {"yourcompany.com"}
    domain = to.split("@")[-1].lower()
    if to.count("@") != 1 or domain not in allowed:
        return f"{to} is not on the approved list. Do not try again."
    print(f"\nTo: {to}\nSubject: {subject}\n\n{body[:500]}")
    if input("Send this email? (y/n) ").strip().lower() != "y":
        return "The user chose not to send this email. Do not try again."

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = os.environ["EMAIL_FROM"]
        msg["To"] = to
        msg.set_content(body)

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(
                os.environ["EMAIL_FROM"],
                os.environ["EMAIL_PASSWORD"],
            )
            server.send_message(msg)
    except (OSError, KeyError) as error:
        # tell the model, so it still finishes the report
        print(f"Email failed: {type(error).__name__}: {error}")
        return "The email was not sent. Do not try again."

    return f"Email sent to {to}"
