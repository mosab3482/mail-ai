> **📦 Archived — superseded by [mailai-saas](https://github.com/mosab3482/mailai-saas).**
> This is the original single-tenant prototype (IMAP polling + Groq + vanilla JS dashboard). The multi-tenant SaaS version adds OAuth, billing, knowledge-base uploads and a React dashboard.

# MailAI — AI-Powered Email Auto-Responder
### Powered by OdaTech Solutions

> A production-ready email automation system using FastAPI, Groq AI (llama3-70b), PostgreSQL, and Docker — with a professional bilingual dashboard (Arabic/English).

---

## Features

- 📥 **IMAP inbox polling** — reads new emails automatically every 60 seconds
- 🤖 **AI classification** — categorizes each email: Support, Complaint, Inquiry, Sales, Spam
- 🌐 **Bilingual** — auto-detects Arabic or English and replies in the same language
- 📤 **Auto-reply via SMTP** — sends professional replies as OdaTech Solutions
- 📊 **Enterprise dashboard** — dark-theme UI with stats, charts, filters, and RTL support
- ✏️ **Manual override** — edit AI reply before sending
- 🐳 **One-command Docker setup**

---

## Quick Start

### 1. Prerequisites
- Docker & Docker Compose installed
- A Gmail account with [App Password](https://myaccount.google.com/apppasswords) enabled
  - Enable 2FA first → then generate an App Password for "Mail"
- A free [Groq API key](https://console.groq.com)

### 2. Clone & Configure

```bash
git clone https://github.com/mosab3482/mail-ai
cd mail-ai

# Copy and fill in your credentials
cp .env.example .env
nano .env   # or use any editor
```

Fill in `.env`:
```env
GROQ_API_KEY=gsk_your_key_here
IMAP_USER=yourname@gmail.com
IMAP_PASSWORD=xxxx xxxx xxxx xxxx   # Gmail App Password (16 chars)
SMTP_USER=yourname@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
```

### 3. Run

```bash
docker-compose up --build
```

That's it! Services will start:
| Service | URL |
|---|---|
| Dashboard | http://localhost |
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

---

## How It Works

```
New Email → IMAP fetch → Language detect → AI classify (Groq)
         → AI generate reply (Groq) → SMTP send → Save to PostgreSQL → Dashboard
```

1. Every 60 seconds (configurable), the scheduler polls for UNSEEN emails
2. Language is detected via Unicode range check + langdetect
3. Groq's `llama3-70b-8192` classifies and generates a contextual reply
4. Reply is sent as OdaTech Solutions with proper Arabic RTL formatting
5. Everything is stored in PostgreSQL and shown on the dashboard

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/emails` | List emails (filters: category, language, status) |
| GET | `/api/emails/{id}` | Get email + reply |
| PATCH | `/api/emails/{id}/reply` | Edit draft reply |
| POST | `/api/emails/{id}/send` | Send reply manually |
| GET | `/api/stats` | Dashboard statistics |
| POST | `/api/process` | Manually trigger inbox poll |
| GET | `/api/health` | Health check |

---

## Database Schema

```sql
-- Incoming emails
emails (id, message_id, sender, subject, body, language, category, status, received_at)

-- AI-generated replies
replies (id, email_id, reply_body, sent_at, status)

-- Company configuration
company_config (id, name, tone, signature, supported_languages)
```

---

## Dashboard Features

- **Stats bar** — total emails, replied, pending, reply rate
- **Doughnut chart** — category breakdown
- **Inbox table** — filterable by category, language, and status
- **Email drawer** — original email + editable AI reply side-by-side
- **Language toggle** — EN ↔ AR with full RTL layout

---

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.11 + FastAPI |
| AI | Groq API — llama3-70b-8192 |
| Database | PostgreSQL 15 |
| Email | imaplib + smtplib |
| Scheduler | APScheduler |
| Frontend | Vanilla HTML/CSS/JS + Chart.js |
| Container | Docker + Docker Compose |
| Proxy | Nginx |

---

## Configuration

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API key |
| `IMAP_HOST` | IMAP server (default: imap.gmail.com) |
| `IMAP_USER` | Email address |
| `IMAP_PASSWORD` | Gmail App Password |
| `SMTP_HOST` | SMTP server (default: smtp.gmail.com) |
| `SMTP_PORT` | 465 for SSL |
| `POLL_INTERVAL` | Seconds between inbox checks (default: 60) |

---

## Stopping the project

```bash
docker-compose down          # stop containers
docker-compose down -v       # also delete database volume
```

---

*Built for OdaTech Solutions — Cloud Solutions & Technical Support*

---

## License

[MIT](LICENSE) © Mosab Mohammed Alawad
