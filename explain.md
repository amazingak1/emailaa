# 📧 Agentic AI — Email Sorter
> *How it works, what it does, and how to customize it.*

---

## 🧠 What Is This?

This is an **Agentic AI** that runs automatically every morning and:

1. Checks your Gmail for **all new (unread) emails** from the last 24 hours
2. **Reads** the subject and sender of each email
3. **Categorizes** each email into groups like Work, Finance, Newsletter, etc.
4. **Creates a dated Gmail label** like `SortedMail/2026-11-25/Work`
5. **Applies that label** to the email in your Gmail inbox
6. Prints a **summary report** of what was sorted

It runs **completely in the background** every day at **8:00 AM IST** — no manual action needed.

---

## 🗂️ Gmail Label Structure Created

After running, you'll see a folder tree in Gmail like this:

```
📁 SortedMail/
   └── 2026-11-25/          ← Today's date
         ├── Work            ← Job emails, meetings, GitHub, Jira
         ├── Finance         ← Bank alerts, invoices, UPI, taxes
         ├── Newsletter      ← Substack, Mailchimp, digests
         ├── Social          ← LinkedIn, Twitter, Instagram
         ├── Shopping        ← Amazon, Flipkart, order tracking
         ├── Alerts          ← OTPs, logins, security alerts
         ├── Promotions      ← Sales, offers, discount emails
         └── Other           ← Everything that doesn't match above
```

Each day gets its own dated subfolder — so your inbox is **sorted by date AND category** automatically.

---

## 📂 Project Files (all in `d:\aaaa\Email\`)

| File | What It Does |
|------|-------------|
| `email_sorter.py` | Defines your **categories and keyword rules** — edit this to customize |
| `explain.md` | This file — full explanation and guide |
| `sidecar.json` (in `.gemini/config/sidecars/`) | The **automation config** — tells the agent when and what to run |

---

## 📱 Telegram Report

Every morning after sorting, the agent sends a report to your **Telegram** like this:

```
📧 Email Sort Report — 2026-11-25
════════════════════
Total sorted: 23

📋 Work: 8
💰 Finance: 3
📰 Newsletter: 5
👥 Social: 2
🛒 Shopping: 1
🔔 Alerts: 2
🗑️ Promotions: 1
📁 Other: 1

✅ Labels applied in Gmail under SortedMail/2026-11-25/
```

**Your Telegram config:**

| Setting | Value |
|---------|-------|
| Bot | `@Email Sorter Bot` |
| Telegram username | `@ArpitKumar_1` |
| Chat ID | `1575398169` |
| Bot Token | stored in `sidecar.json` |

> [!CAUTION]
> Never share your Bot Token publicly — it gives full control of your bot. The token is stored only in `sidecar.json` on your local machine.

---

## ⚙️ How the Agent Sorts Emails

The sorting logic is a **keyword matching system** defined in `email_sorter.py`.

### Step-by-Step Flow

```mermaid
flowchart TD
    A["⏰ 8:00 AM IST Trigger"] --> B["Search Gmail: is:unread newer_than:1d"]
    B --> C{"Any unread emails?"}
    C -- No --> Z["✅ Done — Inbox already clean"]
    C -- Yes --> D["For each email: read subject + sender"]
    D --> E["Match against KEYWORD_RULES"]
    E --> F{"Keyword matched?"}
    F -- Yes --> G["Assign matching category"]
    F -- No --> H["Assign 'Other' category"]
    G --> I["Get today's date YYYY-MM-DD"]
    H --> I
    I --> J["Create Gmail label: SortedMail/DATE/Category"]
    J --> K["Apply label to email message"]
    K --> L{"More emails?"}
    L -- Yes --> D
    L -- No --> M["📊 Print summary report"]
```

### Category Matching Rules

The agent checks if the email's **subject line or sender address** contains any of these keywords:

| Category | Sample Keywords |
|----------|----------------|
| 📋 **Work** | `meeting`, `project`, `deadline`, `github`, `jira`, `review`, `hr` |
| 💰 **Finance** | `invoice`, `bank`, `payment`, `upi`, `receipt`, `tax`, `razorpay` |
| 📰 **Newsletter** | `unsubscribe`, `newsletter`, `digest`, `substack`, `mailchimp` |
| 👥 **Social** | `linkedin`, `twitter`, `instagram`, `facebook`, `mentioned you` |
| 🛒 **Shopping** | `order`, `shipped`, `delivery`, `amazon`, `flipkart`, `tracking` |
| 🔔 **Alerts** | `otp`, `login`, `verification`, `security`, `password reset` |
| 🗑️ **Promotions** | `offer`, `sale`, `discount`, `coupon`, `promo`, `buy now` |
| 📁 **Other** | *(anything that doesn't match above)* |

> [!TIP]
> You can add more keywords anytime by editing `email_sorter.py`. The agent reads that file fresh each time it runs.

---

## 🔐 Gmail Sign-In Status

> [!IMPORTANT]
> The Gmail CLI requires Antigravity to pass credentials through its sandbox.
> If you see `no credentials found`, it means the credential bridge isn't active yet.
> **Fix:** Update Antigravity to the latest version, or try signing out and back in to the Gmail plugin.

**Current known issue:** After a server restart, the OAuth token binding resets.
**Workaround:** Re-sign in to Gmail plugin each session until a future Antigravity update fixes the persistence.

---

## 🕐 Schedule

| Setting | Value |
|---------|-------|
| **Runs at** | 8:00 AM every day |
| **Timezone** | Asia/Kolkata (IST) |
| **Looks at** | Unread emails from the last 24 hours |
| **Max emails per run** | 50 (configurable) |

> [!NOTE]
> The automation runs in **unattended mode** — it can only add labels. It **cannot** send emails, delete emails, or move emails to Trash. This is a safety restriction built into the system.

---

## 🔧 How to Customize

### Add a New Category
Open `email_sorter.py` and:

1. Add to `CATEGORIES` dict:
   ```python
   "🎓 Education": "Education",
   ```

2. Add to `KEYWORD_RULES` dict:
   ```python
   "Education": [
       "coursera", "udemy", "assignment", "lecture", "exam", "university",
   ],
   ```

### Change the Schedule
Open `sidecar.json` and edit `args[0]`:

| Goal | Cron Expression |
|------|----------------|
| Every morning 8 AM | `CRON_TZ=Asia/Kolkata 0 8 * * *` |
| Every 2 hours | `CRON_TZ=Asia/Kolkata 0 */2 * * *` |
| Twice a day (8AM + 6PM) | `CRON_TZ=Asia/Kolkata 0 8,18 * * *` |
| Weekdays only at 9AM | `CRON_TZ=Asia/Kolkata 0 9 * * 1-5` |

### Change How Far Back It Looks
In `sidecar.json`, inside the prompt, change `newer_than:1d` to:
- `newer_than:2d` → last 2 days
- `newer_than:1w` → last week
- `after:2026/11/01` → since a specific date

---

## ☁️ GitHub Actions — Runs Even When Laptop Is Closed

This is the **cloud version** — runs on GitHub's free servers at 8AM IST every day, even if your laptop is off.

### Files Created

| File | Purpose |
|------|---------|
| `email_sorter_cloud.py` | Python script that runs in the cloud |
| `.github/workflows/email_sorter.yml` | GitHub Actions schedule config |

### Setup Steps (one-time, ~15 mins)

**Step 1 — Create a GitHub repo**
1. Go to [github.com/new](https://github.com/new)
2. Name it `email-sorter` → click **Create repository**

**Step 2 — Get Gmail OAuth credentials**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project → Enable **Gmail API**
3. Go to **APIs & Services → Credentials → Create OAuth 2.0 Client ID**
4. Download `credentials.json`
5. Run once locally to generate `token.json`:
   ```bash
   pip install google-auth-oauthlib google-api-python-client
   python -c "
   from google_auth_oauthlib.flow import InstalledAppFlow
   flow = InstalledAppFlow.from_client_secrets_file('credentials.json', ['https://www.googleapis.com/auth/gmail.modify'])
   creds = flow.run_local_server()
   import json; print(json.dumps({'token': creds.token, 'refresh_token': creds.refresh_token}))
   "
   ```
   Copy the printed JSON — that's your `token.json` content.

**Step 3 — Add GitHub Secrets**
Go to your repo → **Settings → Secrets → Actions → New secret**:

| Secret Name | Value |
|-------------|-------|
| `GMAIL_CREDENTIALS_JSON` | Full contents of `credentials.json` |
| `GMAIL_TOKEN_JSON` | JSON printed in Step 2 |
| `TELEGRAM_BOT_TOKEN` | `9254307847:AAFZCLJQWd1J5w0l14gPO-WuBlAzTjWsToU` |
| `TELEGRAM_CHAT_ID` | `1575398169` |

**Step 4 — Push files to GitHub**
```bash
cd d:\aaaa\Email
git init
git add email_sorter_cloud.py .github/
git commit -m "Add email sorter"
git remote add origin https://github.com/YOUR_USERNAME/email-sorter.git
git push -u origin main
```

**Step 5 — Test it manually**
Go to your repo → **Actions** tab → **Daily Email Sorter** → click **Run workflow**

> [!TIP]
> After the first successful manual run, it will automatically run every day at 8:00 AM IST — laptop closed or not!

---

## ▶️ How to Enable the Local Automation

1. Open the [Automations Dashboard](sidecar://dashboard)
2. Find **"Daily Email Sorter"**
3. Click the **Enable** toggle
4. It will run automatically every day at 8:00 AM IST

---

## 🧪 How to Test It Right Now

Just say to the agent:

> *"Run the email sorter now — check my unread emails from today and sort them into categories with Gmail labels."*

---

## 📊 Sample Summary Report

After each run, the agent prints something like:

```
📧 Email Sort Complete — 2026-11-25
════════════════════════════════════
Total emails sorted: 23

Category         Count  Label Applied
─────────────────────────────────────
📋 Work            8    SortedMail/2026-11-25/Work
💰 Finance         3    SortedMail/2026-11-25/Finance
📰 Newsletter      5    SortedMail/2026-11-25/Newsletter
👥 Social          2    SortedMail/2026-11-25/Social
🛒 Shopping        1    SortedMail/2026-11-25/Shopping
🔔 Alerts          2    SortedMail/2026-11-25/Alerts
🗑️ Promotions      1    SortedMail/2026-11-25/Promotions
📁 Other           1    SortedMail/2026-11-25/Other
```

---

## 🔍 Architecture Overview

```mermaid
flowchart LR
    A["⏰ Cron Scheduler\n8AM IST daily"] --> B["Antigravity Agent\nFresh conversation"]
    B --> C["Reads email_sorter.py\nCategories + Rules"]
    B --> D["Gmail CLI\ngmail readonly search"]
    D --> E["Gmail API\nGoogle Servers"]
    E --> D
    D --> B
    B --> F["gmail mutate create-label\ngmail mutate add-label"]
    F --> E
    B --> G["📊 Summary Report\nprinted to conversation"]
```

---

*Last updated: 2026-11-25 | Timezone: Asia/Kolkata (IST)*
