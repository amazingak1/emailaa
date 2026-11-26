# 📧 Agentic AI — Email Sorter
> *Automated Gmail triage and Telegram digest bot running on GitHub Actions.*

---

## 🧠 What Is This?

This workflow checks your Gmail (`arpit.2327cseai1143@kiet.edu`) for **unread emails from the last 24 hours**, classifies each email into categories, applies dated Gmail labels, and sends a categorized summary report to your **Telegram** twice daily (**8:00 AM** and **2:00 PM IST**) — even when your laptop is closed.

---

## 🗂️ Gmail Label Structure Created

```
📁 SortedMail/
   └── YYYY-MM-DD/
         ├── Superset     ← Placement portal emails from Superset
         ├── CRPC KIET    ← Campus placement / CRPC / TPO emails
         ├── Useless      ← Lost & found items (ID cards, bottles, earbuds, etc.)
         └── Other        ← Everything else
```

---

## 📂 Project Files

| File | Purpose |
|------|---------|
| `email_sorter_cloud.py` | Cloud Python script that fetches unread mail, applies labels, and sends the Telegram digest |
| `.github/workflows/email_sorter.yml` | GitHub Actions workflow (`schedule` + `workflow_dispatch`) |
| `email_sorter.py` | Local reference of categories and keyword rules |
| `Readme.md` | Documentation and setup guide |

---

## ⚙️ Category Matching Rules

`email_sorter_cloud.py` checks each email's **subject, sender, and snippet** against `KEYWORD_RULES`:

| Category | Keywords |
|----------|----------|
| 💼 **Superset** | `superset`, `joinsuperset` |
| 🎓 **CRPC KIET** | `crpc`, `placement`, `tpo`, `corporate relations` |
| 🗑️ **Useless** | `lost`, `lost and found`, `lost & found`, `found near`, `missing`, `id card`, `water bottle`, `earbuds`, `airpods`, `umbrella`, `calculator`, `keys`, `wallet`, `charger`, `spectacles`, `glasses` |
| 📁 **Other** | *(anything that does not match above)* |

---

## 🔐 Required GitHub Repository Secrets

Under **Settings → Secrets and variables → Actions → Repository secrets**:

| Secret Name | Value |
|-------------|-------|
| `GMAIL_CREDENTIALS_JSON` | Contents of Google Cloud OAuth Client `credentials.json` (`Desktop app`) |
| `GMAIL_TOKEN_JSON` | JSON containing `token` and `refresh_token` |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token from `@BotFather` |
| `TELEGRAM_CHAT_ID` | Your Telegram chat ID (`1575398169`) |

---

## ⏰ Schedule & Reliability Notes

The workflow in `.github/workflows/email_sorter.yml` uses:
- `32 2 * * *` (~8:02 AM IST)
- `32 8 * * *` (~2:02 PM IST)

> [!IMPORTANT]
> **Why GitHub Actions `schedule` can miss runs:**
> - **Private repos / free accounts:** GitHub's shared cron queue frequently delays or silently drops scheduled runs, and GitHub disables scheduled workflows after 60 days without commits.
> - **Default branch only:** Scheduled triggers only run on the repository's **Default branch** (`main`).
> - **Workflow enabled:** Check **Actions → Daily Email Sorter** for any *"This workflow has been disabled"* banner.

### 100% Exact-Time Trigger (Optional External Cron)
If GitHub Actions' built-in `schedule` keeps skipping runs on your private repo, trigger `workflow_dispatch` on time via **cron-job.org** (free):

1. Create a GitHub Fine-grained Personal Access Token (**Actions: Read and write** on `emailaa`).
2. On **cron-job.org**, schedule a `POST` request at `08:00` and `14:00` (`Asia/Kolkata`):
   - **URL:** `https://api.github.com/repos/amazingak1/emailaa/actions/workflows/email_sorter.yml/dispatches`
   - **Headers:** `Authorization: Bearer <TOKEN>`, `Accept: application/vnd.github+json`
   - **Body:** `{"ref":"main"}`
