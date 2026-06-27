"""
Webhook Listener
A lightweight Flask server that receives webhooks from
n8n, Typebot, or any external tool and processes them.
Author: Tajudeen Opeyemi
"""

from flask import Flask, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

LOG_FILE = "webhook_log.json"


def log_webhook(source, payload):
    """Log incoming webhook data to a JSON file."""
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            logs = json.load(f)

    logs.append({
        "timestamp": datetime.now().isoformat(),
        "source": source,
        "payload": payload
    })

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2, default=str)


def process_new_lead(data):
    """Process a new lead from a chatbot or contact form."""
    name = data.get("name", "Unknown")
    email = data.get("email", "")
    message = data.get("message", "")

    print(f"New lead received: {name} ({email})")
    print(f"Message: {message}")

    lead = {
        "name": name,
        "email": email,
        "message": message,
        "source": data.get("source", "website"),
        "last_contact": datetime.now().isoformat(),
        "followup_count": 0,
        "status": "new"
    }

    leads_file = "leads.json"
    leads = []
    if os.path.exists(leads_file):
        with open(leads_file, "r") as f:
            leads = json.load(f)

    leads.append(lead)
    with open(leads_file, "w") as f:
        json.dump(leads, f, indent=2, default=str)

    return lead


@app.route("/webhook/lead", methods=["POST"])
def receive_lead():
    """Endpoint for new lead webhooks from n8n or Typebot."""
    data = request.json or {}
    log_webhook("lead_capture", data)
    lead = process_new_lead(data)
    return jsonify({
        "status": "success",
        "message": f"Lead {lead['name']} received and logged.",
        "lead_id": len(json.load(open("leads.json"))) - 1
    }), 200


@app.route("/webhook/notification", methods=["POST"])
def receive_notification():
    """Endpoint for general notifications from n8n workflows."""
    data = request.json or {}
    log_webhook("notification", data)
    print(f"Notification: {data.get('message', 'No message')}")
    return jsonify({"status": "received"}), 200


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }), 200


if __name__ == "__main__":
    print("Webhook listener starting on port 5000...")
    app.run(host="0.0.0.0", port=5000, debug=False)
