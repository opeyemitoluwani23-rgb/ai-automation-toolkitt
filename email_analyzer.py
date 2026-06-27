"""
Email Inbox Analyzer
Connects to Gmail via IMAP, reads recent emails,
and categorizes them by priority level.
Author: Tajudeen Opeyemi
"""

import imaplib
import email
from email.header import decode_header
from datetime import datetime, timedelta
import json


def connect_to_gmail(username, app_password):
    """Establish IMAP connection to Gmail."""
    imap = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(username, app_password)
    return imap


def fetch_recent_emails(imap, folder="INBOX", days=3, limit=20):
    """Fetch emails from the last N days."""
    imap.select(folder, readonly=True)
    since_date = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
    status, messages = imap.search(None, f'(SINCE "{since_date}")')

    if status != "OK":
        return []

    email_ids = messages[0].split()[-limit:]
    emails = []

    for eid in email_ids:
        status, msg_data = imap.fetch(eid, "(RFC822)")
        if status != "OK":
            continue

        msg = email.message_from_bytes(msg_data[0][1])
        subject = decode_header_value(msg["Subject"])
        sender = decode_header_value(msg["From"])
        date = msg["Date"]

        emails.append({
            "id": eid.decode(),
            "subject": subject,
            "from": sender,
            "date": date,
            "read": "\\Seen" in str(msg_data)
        })

    return emails


def decode_header_value(value):
    """Decode email header to readable string."""
    if value is None:
        return ""
    decoded, encoding = decode_header(value)[0]
    if isinstance(decoded, bytes):
        return decoded.decode(encoding or "utf-8", errors="replace")
    return decoded


def categorize_by_priority(emails, priority_senders=None):
    """
    Sort emails into priority categories:
    - urgent: from priority senders or flagged
    - followup: needs a response
    - routine: everything else
    """
    if priority_senders is None:
        priority_senders = []

    categories = {
        "urgent": [],
        "followup": [],
        "routine": []
    }

    for em in emails:
        sender_lower = em["from"].lower()
        is_priority = any(ps.lower() in sender_lower for ps in priority_senders)

        if is_priority:
            categories["urgent"].append(em)
        elif not em.get("read", False):
            categories["followup"].append(em)
        else:
            categories["routine"].append(em)

    return categories


def generate_summary(categories):
    """Generate a clean text summary of inbox status."""
    total = sum(len(v) for v in categories.values())
    lines = [
        f"Inbox Summary ({datetime.now().strftime('%Y-%m-%d %H:%M')})",
        f"{'='*45}",
        f"Total emails reviewed: {total}",
        f"Urgent items: {len(categories['urgent'])}",
        f"Needs follow-up: {len(categories['followup'])}",
        f"Routine: {len(categories['routine'])}",
        "",
    ]

    if categories["urgent"]:
        lines.append("URGENT:")
        for em in categories["urgent"]:
            lines.append(f"  - {em['from']}: {em['subject']}")
        lines.append("")

    if categories["followup"]:
        lines.append("NEEDS FOLLOW-UP:")
        for em in categories["followup"]:
            lines.append(f"  - {em['from']}: {em['subject']}")
        lines.append("")

    return "\n".join(lines)


def run_analyzer():
    """Main function to analyze inbox."""
    config_path = "config.json"

    with open(config_path, "r") as f:
        config = json.load(f)

    print("Connecting to Gmail...")
    imap = connect_to_gmail(config["email"], config["app_password"])

    print("Fetching recent emails...")
    emails = fetch_recent_emails(imap, days=config.get("scan_days", 3))

    print("Categorizing...")
    categories = categorize_by_priority(
        emails,
        priority_senders=config.get("priority_senders", [])
    )

    summary = generate_summary(categories)
    print(summary)

    imap.logout()
    print("Done.")


if __name__ == "__main__":
    run_analyzer()
