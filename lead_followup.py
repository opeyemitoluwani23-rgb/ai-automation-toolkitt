"""
Lead Follow-Up Automation Script
Tracks leads and sends follow-up reminders based on configurable timing rules.
Author: Tajudeen Opeyemi
"""

import json
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
from pathlib import Path


def load_config(config_path="config.json"):
    """Load configuration from JSON file."""
    with open(config_path, "r") as f:
        return json.load(f)


def load_leads(leads_path="leads.json"):
    """Load leads from JSON file."""
    path = Path(leads_path)
    if not path.exists():
        return []
    with open(leads_path, "r") as f:
        return json.load(f)


def save_leads(leads, leads_path="leads.json"):
    """Save updated leads back to JSON file."""
    with open(leads_path, "w") as f:
        json.dump(leads, f, indent=2, default=str)


def get_leads_due_for_followup(leads, followup_days):
    """
    Check which leads are due for a follow-up based on
    the number of days since their last contact.
    """
    due_leads = []
    today = datetime.now()

    for lead in leads:
        last_contact = datetime.fromisoformat(lead["last_contact"])
        days_since = (today - last_contact).days
        followup_count = lead.get("followup_count", 0)

        if followup_count < len(followup_days):
            next_followup_day = followup_days[followup_count]
            if days_since >= next_followup_day:
                due_leads.append(lead)

    return due_leads


def send_followup_email(lead, config):
    """Send a follow-up email to a lead."""
    subject = f"Following up - {lead['name']}"
    body = f"""Hi {lead['name']},

I wanted to follow up on our previous conversation about {lead.get('topic', 'your project')}.

I understand you might be busy, but I wanted to make sure you have everything you need to move forward.

Feel free to reply to this email or book a time to chat at your convenience.

Best regards,
Tajudeen Opeyemi
AI Automation Specialist
"""
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = config["email"]
    msg["To"] = lead["email"]

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(config["email"], config["app_password"])
            server.sendmail(config["email"], lead["email"], msg.as_string())
        print(f"Follow-up sent to {lead['name']} ({lead['email']})")
        return True
    except Exception as e:
        print(f"Failed to send to {lead['name']}: {e}")
        return False


def run_followup_check():
    """Main function to check and send follow-ups."""
    config = load_config()
    leads = load_leads()
    followup_days = config.get("followup_days", [1, 3, 7])

    print(f"Checking {len(leads)} leads for follow-ups...")
    print(f"Follow-up schedule: Day {', Day '.join(map(str, followup_days))}")

    due_leads = get_leads_due_for_followup(leads, followup_days)

    if not due_leads:
        print("No leads due for follow-up today.")
        return

    print(f"Found {len(due_leads)} leads due for follow-up:")

    for lead in due_leads:
        success = send_followup_email(lead, config)
        if success:
            lead["followup_count"] = lead.get("followup_count", 0) + 1
            lead["last_followup"] = datetime.now().isoformat()

    save_leads(leads)
    print("Follow-up check complete.")


if __name__ == "__main__":
    run_followup_check()
