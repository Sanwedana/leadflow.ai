# LeadFlow AI

**Live Hosted URL:** ( https://leadflow-ai-j61y.onrender.com )

**Demo Video URL:** ( https://drive.google.com/file/d/1U0JuAgFKiv9R-zPNyXSMT5OwNZtuobTz/view?usp=sharing )



LeadFlow AI captures business enquiries, answers visitor questions with NVIDIA's API, and organizes leads in a password-protected dashboard.

## Features

- AI chat assistant powered by NVIDIA.
- Public enquiry form backed by SQLite.
- Automatic Hot, Warm, or Cold lead prioritization.
- Admin sign-in with session checks and CSRF protection for sign-in and sign-out.
- Dashboard totals, seven-day activity, lead distribution charts, and a recent-leads table.

## Lead priority rules

Classification uses simple wording rules:

- **Hot:** mentions urgency, a quote or quotation, pricing, a purchase, a demo, or readiness to proceed.
- **Cold:** explicitly signals low or delayed intent, such as `just browsing`, `no rush`, or `maybe later`.
- **Warm:** does not match either group.

## Project structure

```text
LeadFlow/
|-- app.py                 # Flask routes and admin authentication
|-- database.py            # SQLite storage, classification, and dashboard stats
|-- leads.db               # SQLite data file
|-- modules/
|   `-- chatbot.py         # NVIDIA API client
|-- templates/
|   |-- index.html         # Public landing page
|   |-- login.html         # Admin login
|   `-- admin.html         # Protected dashboard
|-- static/
|   |-- css/style.css
|   `-- js/
|       |-- script.js
|       `-- dashboard.js
|-- test_ai.py
|-- test_database.py
`-- requirements.txt
```

## Routes

| Route | Purpose | Access |
| --- | --- | --- |
| `/` | Landing page, chat, and enquiry form | Public |
| `/chat` | Send a question to the NVIDIA-backed assistant | Public, `POST` JSON |
| `/submit-lead` | Save an enquiry and return its priority | Public, `POST` JSON |
| `/login` | Admin sign-in | Public |
| `/admin` | Lead statistics, charts, and recent records | Signed in |
| `/logout` | End the admin session | Signed in, `POST` |

## Architecture

```mermaid
flowchart LR
    Visitor[Visitor browser] -->|HTML and static assets| Flask[Flask app]
    Visitor -->|Chat question| Flask
    Flask -->|OpenAI-compatible request| NVIDIA[NVIDIA API]
    NVIDIA -->|Assistant response| Flask
    Visitor -->|Enquiry form| Flask
    Flask -->|Classify and save| SQLite[(leads.db)]
    Admin[Admin browser] -->|Sign in| Flask
    Flask -->|Read leads and aggregates| SQLite
    Flask -->|Dashboard data| Admin
```

## Deployment configuration

Set these environment variables in the hosting provider's secret settings:

- `NVIDIA_API_KEY`
- `NVIDIA_MODEL`
- `FLASK_SECRET_KEY`
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD`
- `FLASK_DEBUG=false`
- `WEB_CONCURRENCY=1` on a low-memory instance
- `SESSION_COOKIE_SECURE=true` when the app is served over HTTPS

For Render, use `pip install -r requirements.txt` as the build command and `gunicorn app:app --workers 1 --timeout 120` as the start command on a low-memory instance.

Never commit `.env` or include secret values in this README. Use a long, unique admin password for any public deployment. If an API key was ever placed in source code, revoke it and create a replacement.

The lead database needs persistent storage. Hosting platforms with ephemeral filesystems can discard SQLite data after a restart or redeploy; attach a persistent disk or use a managed database. Chart.js loads from a CDN, so charts require network access from the browser.

The included login is intended for a small project. A public production service should also use a production WSGI server and add login rate limiting, monitoring, and regular database backups.
