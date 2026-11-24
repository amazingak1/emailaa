"""
email_sorter_cloud.py
=====================
Cloud version of the Email Sorter — runs on GitHub Actions.
Reads Gmail via API, sorts emails into categories, sends Telegram report.

Requirements:
  pip install google-auth google-auth-oauthlib google-auth-httplib2
              google-api-python-client requests

Secrets needed in GitHub repo (Settings → Secrets → Actions):
  GMAIL_TOKEN_JSON        — contents of token.json (OAuth refresh token)
  GMAIL_CREDENTIALS_JSON  — contents of credentials.json (OAuth client)
  TELEGRAM_BOT_TOKEN      — your bot token
  TELEGRAM_CHAT_ID        — your chat ID
"""

import os
import json
import base64
import requests
from datetime import datetime, timezone, timedelta
from email import message_from_bytes
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# ─── CONFIG ───────────────────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID   = os.environ["TELEGRAM_CHAT_ID"]

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

IST = timezone(timedelta(hours=5, minutes=30))
TODAY = datetime.now(IST).strftime("%Y-%m-%d")

# ─── CATEGORIES & KEYWORDS ────────────────────────────────────────────────────

KEYWORD_RULES = {
    "Work":        ["meeting","project","deadline","report","task","jira","github",
                    "gitlab","pull request","review","office","team","hr","salary","appraisal"],
    "Finance":     ["invoice","payment","bank","statement","transaction","credit card",
                    "debit","tax","receipt","refund","razorpay","paytm","gpay","upi","neft","imps"],
    "Newsletter":  ["unsubscribe","newsletter","weekly digest","monthly update",
                    "substack","mailchimp","campaign","edition"],
    "Social":      ["linkedin","twitter","instagram","facebook","reddit",
                    "connection","follower","mentioned you","tagged you"],
    "Shopping":    ["order","shipped","delivery","tracking","amazon","flipkart",
                    "myntra","out for delivery","delivered"],
    "Alerts":      ["alert","otp","verification","login","security",
                    "password reset","2fa","unauthorized","suspicious"],
    "Promotions":  ["offer","sale","discount","deal","coupon","off",
                    "limited time","exclusive","promo","buy now"],
}

CATEGORY_EMOJI = {
    "Work": "📋", "Finance": "💰", "Newsletter": "📰",
    "Social": "👥", "Shopping": "🛒", "Alerts": "🔔",
    "Promotions": "🗑️", "Other": "📁",
}

# ─── AUTH ─────────────────────────────────────────────────────────────────────

def get_gmail_service():
    creds_json  = json.loads(os.environ["GMAIL_CREDENTIALS_JSON"])
    token_json  = json.loads(os.environ["GMAIL_TOKEN_JSON"])

    creds = Credentials(
        token=token_json.get("token"),
        refresh_token=token_json.get("refresh_token"),
        token_uri=creds_json["installed"]["token_uri"],
        client_id=creds_json["installed"]["client_id"],
        client_secret=creds_json["installed"]["client_secret"],
        scopes=SCOPES,
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return build("gmail", "v1", credentials=creds)

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def categorize(subject: str, sender: str) -> str:
    text = (subject + " " + sender).lower()
    for category, keywords in KEYWORD_RULES.items():
        if any(kw in text for kw in keywords):
            return category
    return "Other"

def get_snippet(service, msg_id: str) -> str:
    """Get a short plain-text snippet from an email."""
    try:
        msg = service.users().messages().get(
            userId="me", id=msg_id, format="full"
        ).execute()
        snippet = msg.get("snippet", "")
        return snippet[:120].strip() + ("..." if len(snippet) > 120 else "")
    except Exception:
        return ""

def get_or_create_label(service, name: str, label_cache: dict) -> str:
    if name in label_cache:
        return label_cache[name]
    # Try to create (Gmail ignores duplicates gracefully)
    try:
        result = service.users().labels().create(
            userId="me", body={"name": name}
        ).execute()
        label_cache[name] = result["id"]
        return result["id"]
    except Exception:
        # Label may already exist — find it
        labels = service.users().labels().list(userId="me").execute().get("labels", [])
        for lbl in labels:
            if lbl["name"] == name:
                label_cache[name] = lbl["id"]
                return lbl["id"]
    return None

def apply_label(service, msg_id: str, label_id: str):
    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"addLabelIds": [label_id]}
    ).execute()

# ─── TELEGRAM ─────────────────────────────────────────────────────────────────

def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    # Split if too long (Telegram max = 4096 chars)
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        requests.post(url, json={
            "chat_id":    TELEGRAM_CHAT_ID,
            "text":       chunk,
            "parse_mode": "Markdown",
        })

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print("🔐 Connecting to Gmail...")
    service = get_gmail_service()

    print("🔍 Fetching unread emails from last 24h...")
    results = service.users().messages().list(
        userId="me",
        q="is:unread newer_than:1d",
        maxResults=50,
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        send_telegram(f"✅ *{TODAY}* — Inbox clean!\nNo new unread emails in the last 24 hours.")
        print("No emails found.")
        return

    print(f"📬 Found {len(messages)} emails. Processing...")

    # Group emails by category
    grouped = {cat: [] for cat in list(KEYWORD_RULES.keys()) + ["Other"]}
    label_cache = {}

    for m in messages:
        msg_id = m["id"]

        # Get headers
        full = service.users().messages().get(
            userId="me", id=msg_id, format="metadata",
            metadataHeaders=["From", "Subject"]
        ).execute()

        headers = {h["name"]: h["value"] for h in full.get("payload", {}).get("headers", [])}
        sender  = headers.get("From", "Unknown")
        subject = headers.get("Subject", "(no subject)")

        # Categorize
        category = categorize(subject, sender)

        # Get snippet
        snippet = get_snippet(service, msg_id)

        # Apply Gmail label
        label_name = f"SortedMail/{TODAY}/{category}"
        label_id   = get_or_create_label(service, label_name, label_cache)
        if label_id:
            apply_label(service, msg_id, label_id)

        grouped[category].append({
            "sender":  sender,
            "subject": subject,
            "snippet": snippet,
        })
        print(f"  ✅ [{category}] {subject[:50]}")

    # ── Build Telegram Report ──────────────────────────────────────────────
    total = len(messages)
    report = f"📧 *Email Sort Report — {TODAY}*\n{'═'*22}\nTotal: *{total} new emails*\n\n"

    for cat, emoji in CATEGORY_EMOJI.items():
        emails = grouped.get(cat, [])
        if not emails:
            continue
        report += f"{emoji} *{cat.upper()} ({len(emails)})*\n"
        for e in emails:
            sender_short = e["sender"].split("<")[0].strip() or e["sender"]
            report += f"• *{sender_short}*\n"
            report += f"  📌 {e['subject']}\n"
            if e["snippet"]:
                report += f"  💬 _{e['snippet']}_\n"
            report += "\n"

    report += f"✅ _Sorted in Gmail → SortedMail/{TODAY}/_"

    print("\n📤 Sending Telegram report...")
    send_telegram(report)
    print("✅ Done!")

if __name__ == "__main__":
    main()
