"""
email_sorter_cloud.py
=====================
Cloud version of the Email Sorter — runs on GitHub Actions.
Reads Gmail via API, sorts emails into categories, sends Telegram report.

Requirements:
  pip install google-auth google-auth-oauthlib google-auth-httplib2
              google-api-python-client requests

Secrets needed in GitHub repo (Settings -> Secrets -> Actions):
  GMAIL_TOKEN_JSON        — contents of token.json (OAuth refresh token)
  GMAIL_CREDENTIALS_JSON  — contents of credentials.json (OAuth client)
  TELEGRAM_BOT_TOKEN      — your bot token
  TELEGRAM_CHAT_ID        — your chat ID
"""

import html
import json
import os
import re
from datetime import datetime, timedelta, timezone

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# ─── CONFIG ───────────────────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"].strip()
TELEGRAM_CHAT_ID   = os.environ["TELEGRAM_CHAT_ID"].strip()

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

IST = timezone(timedelta(hours=5, minutes=30))
TODAY = datetime.now(IST).strftime("%Y-%m-%d")

# ─── CATEGORIES & KEYWORDS ────────────────────────────────────────────────────

KEYWORD_RULES = {
    "Superset":  ["superset", "joinsuperset"],
    "CRPC KIET": ["crpc", "placement", "tpo", "corporate relations"],
    "Useless":   ["lost", "lost and found", "lost & found", "found near",
                  "missing", "id card", "water bottle", "earbuds", "airpods",
                  "umbrella", "calculator", "keys", "wallet", "charger",
                  "spectacles", "glasses"],
}

CATEGORY_EMOJI = {
    "Superset": "💼", "CRPC KIET": "🎓", "Useless": "🗑️", "Other": "📁",
}

# ─── AUTH ─────────────────────────────────────────────────────────────────────

def _load_secret_json(name: str) -> dict:
    raw = os.environ.get(name, "").strip()
    if not raw:
        raise RuntimeError(f"Missing or empty environment secret: {name}")
    return json.loads(raw)

def get_gmail_service():
    creds_json = _load_secret_json("GMAIL_CREDENTIALS_JSON")
    token_json = _load_secret_json("GMAIL_TOKEN_JSON")
    client_cfg = creds_json.get("installed") or creds_json.get("web")
    if not client_cfg:
        raise RuntimeError("GMAIL_CREDENTIALS_JSON must contain 'installed' or 'web' OAuth client config")

    creds = Credentials(
        token=token_json.get("token"),
        refresh_token=token_json.get("refresh_token"),
        token_uri=client_cfg["token_uri"],
        client_id=client_cfg["client_id"],
        client_secret=client_cfg["client_secret"],
        scopes=SCOPES,
    )
    if creds.refresh_token:
        creds.refresh(Request())

    return build("gmail", "v1", credentials=creds)

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def categorize(subject: str, sender: str, snippet: str = "") -> str:
    text = (subject + " " + sender + " " + snippet).lower()
    for category, keywords in KEYWORD_RULES.items():
        if category == "Superset":
            if any(kw in text for kw in keywords):
                return category
        elif any(re.search(rf"\b{re.escape(kw)}\b", text) for kw in keywords):
            return category
    return "Other"

def get_snippet(service, msg_id: str) -> str:
    """Get a short plain-text snippet from an email."""
    try:
        msg = service.users().messages().get(
            userId="me", id=msg_id, format="minimal"
        ).execute()
        snippet = html.unescape(msg.get("snippet", "")).strip()
        return snippet[:120].strip() + ("..." if len(snippet) > 120 else "")
    except Exception:
        return ""

def get_or_create_label(service, name: str, label_cache: dict) -> str | None:
    if name in label_cache:
        return label_cache[name]
    try:
        result = service.users().labels().create(
            userId="me", body={"name": name}
        ).execute()
        label_cache[name] = result["id"]
        return result["id"]
    except Exception:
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

def send_telegram(text: str, parse_mode: str = "HTML"):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    chunks = [text[i:i + 4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": chunk}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        resp = requests.post(url, json=payload, timeout=15)
        if not resp.ok and parse_mode:
            # Fallback to plain text if HTML formatting fails on unexpected characters
            print(f"⚠️ Telegram {parse_mode} rejected ({resp.status_code}): {resp.text}; retrying plain text...")
            resp = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": chunk}, timeout=15)
        resp.raise_for_status()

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
        send_telegram(f"✅ <b>{html.escape(TODAY)}</b> — Inbox clean!\nNo new unread emails in the last 24 hours.")
        print("No emails found.")
        return

    print(f"📬 Found {len(messages)} emails. Processing...")

    grouped = {cat: [] for cat in list(KEYWORD_RULES.keys()) + ["Other"]}
    label_cache = {}

    for m in messages:
        msg_id = m["id"]

        full = service.users().messages().get(
            userId="me", id=msg_id, format="metadata",
            metadataHeaders=["From", "Subject"]
        ).execute()

        headers = {h["name"]: h["value"] for h in full.get("payload", {}).get("headers", [])}
        sender  = headers.get("From", "Unknown")
        subject = headers.get("Subject", "(no subject)")

        snippet  = get_snippet(service, msg_id)
        category = categorize(subject, sender, snippet)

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

    total = len(messages)
    report = f"📧 <b>Email Sort Report — {html.escape(TODAY)}</b>\n{'═' * 22}\nTotal: <b>{total} new emails</b>\n\n"

    for cat, emoji in CATEGORY_EMOJI.items():
        emails = grouped.get(cat, [])
        if not emails:
            continue
        report += f"{emoji} <b>{html.escape(cat.upper())} ({len(emails)})</b>\n"
        for e in emails:
            sender_short = e["sender"].split("<")[0].strip().strip('"') or e["sender"]
            report += f"• <b>{html.escape(sender_short)}</b>\n"
            report += f"  📌 {html.escape(e['subject'])}\n"
            if e["snippet"]:
                report += f"  💬 <i>{html.escape(e['snippet'])}</i>\n"
            report += "\n"

    report += f"✅ <i>Sorted in Gmail → SortedMail/{html.escape(TODAY)}/</i>"

    print("\n📤 Sending Telegram report...")
    send_telegram(report)
    print("✅ Done!")

if __name__ == "__main__":
    main()
