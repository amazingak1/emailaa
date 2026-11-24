"""
Email Sorting Agent Script
==========================
This script is meant to be called by the AI agent (via agentapi / scheduled run).
It defines the CATEGORIES and RULES used to classify emails.

The agent reads this file to understand sorting logic.
To customize: edit CATEGORIES and KEYWORD_RULES below.
"""

# ─────────────────────────────────────────────
# CATEGORY DEFINITIONS
# Edit these to match your preferred label names
# ─────────────────────────────────────────────
CATEGORIES = {
    "📋 Work":         "Work",
    "💰 Finance":      "Finance",
    "📰 Newsletter":   "Newsletter",
    "👥 Social":       "Social",
    "🛒 Shopping":     "Shopping",
    "🔔 Alerts":       "Alerts",
    "🗑️ Promotions":   "Promotions",
    "📁 Other":        "Other",
}

# ─────────────────────────────────────────────
# KEYWORD RULES (sender / subject keywords)
# Add your own keywords under each category
# ─────────────────────────────────────────────
KEYWORD_RULES = {
    "Work": [
        "meeting", "project", "deadline", "report", "task",
        "jira", "github", "gitlab", "pull request", "review",
        "office", "team", "hr", "salary", "appraisal",
    ],
    "Finance": [
        "invoice", "payment", "bank", "statement", "transaction",
        "credit card", "debit", "tax", "receipt", "refund",
        "razorpay", "paytm", "gpay", "upi", "neft", "imps",
    ],
    "Newsletter": [
        "unsubscribe", "newsletter", "weekly digest", "monthly update",
        "substack", "mailchimp", "campaign", "edition",
    ],
    "Social": [
        "linkedin", "twitter", "instagram", "facebook", "reddit",
        "connection", "follower", "mentioned you", "tagged you",
    ],
    "Shopping": [
        "order", "shipped", "delivery", "tracking", "amazon",
        "flipkart", "myntra", "out for delivery", "delivered",
    ],
    "Alerts": [
        "alert", "otp", "verification", "login", "security",
        "password reset", "2fa", "unauthorized", "suspicious",
    ],
    "Promotions": [
        "offer", "sale", "discount", "deal", "coupon", "off",
        "limited time", "exclusive", "promo", "buy now",
    ],
}

# ─────────────────────────────────────────────
# HOW THE AGENT USES THIS
# ─────────────────────────────────────────────
# The agent (AI) will:
# 1. Run: gmail readonly search "is:unread newer_than:1d" --max 50
# 2. For each email, check subject + sender against KEYWORD_RULES
# 3. Assign the matching CATEGORY label
# 4. Run: gmail mutate create-label "SortedMail/YYYY-MM-DD/Category"
# 5. Run: gmail mutate add-label MESSAGE_ID LABEL_ID
# 6. Mark email as processed (no duplicate sorting)
#
# Label structure created in Gmail:
#   SortedMail/
#     └── 2026-11-25/
#           ├── Work
#           ├── Finance
#           ├── Newsletter
#           └── ...
