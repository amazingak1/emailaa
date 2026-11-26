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
    "💼 Superset":   "Superset",
    "🎓 CRPC KIET":  "CRPC KIET",
    "🗑️ Useless":    "Useless",
    "📁 Other":      "Other",
}

# ─────────────────────────────────────────────
# KEYWORD RULES (sender / subject / snippet keywords)
# Add your own keywords under each category
# ─────────────────────────────────────────────
KEYWORD_RULES = {
    "Superset": [
        "superset", "joinsuperset",
    ],
    "CRPC KIET": [
        "crpc", "placement", "tpo", "corporate relations",
    ],
    "Useless": [
        "lost", "lost and found", "lost & found", "found near",
        "missing", "id card", "water bottle", "earbuds", "airpods",
        "umbrella", "calculator", "keys", "wallet", "charger",
        "spectacles", "glasses",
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
