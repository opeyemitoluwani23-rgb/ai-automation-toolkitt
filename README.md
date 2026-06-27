# AI Automation Toolkit

A collection of Python utilities for AI agent deployment, workflow automation, and business tool integration.

## What This Does

This toolkit contains scripts I use in my daily work as an AI Automation Specialist. It covers:

- **Lead Follow-Up Automation** — Automatically tracks and follows up with leads based on configurable timing rules
- **Email Inbox Analyzer** — Connects to Gmail via IMAP, reads recent emails, and categorizes them by priority
- **Webhook Listener** — A lightweight Flask server that receives webhooks from n8n, Typebot, or any external tool and processes them

## Tech Stack

- Python 3.10+
- Flask (webhook handling)
- IMAP/SMTP (email automation)
- JSON (configuration management)

## Setup

```bash
pip install -r requirements.txt
python lead_followup.py
```

## Configuration

Copy `config.example.json` to `config.json` and fill in your credentials:

```json
{
  "email": "your-email@gmail.com",
  "followup_days": [1, 3, 7],
  "priority_senders": ["client@example.com"]
}
```

## Author

**Tajudeen Opeyemi**  
AI Automation Specialist | OpenClaw | n8n | Microsoft Power Platform  
[LinkedIn](https://linkedin.com/in/tajudeen-opeyemi) | opeyemitoluwani23@gmail.com
