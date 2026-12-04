# LeadFlow AI

LeadFlow AI is a small Flask application for capturing business enquiries, answering visitor questions with NVIDIA's API, and reviewing leads in a password-protected dashboard.

## Features

- Public landing page with an AI chat assistant and enquiry form.
- NVIDIA chat completions through its OpenAI-compatible API.
- SQLite lead storage with automatic Hot, Warm, or Cold prioritization.
- Admin sign-in with session-based access control and CSRF checks for sign-in and sign-out.
- Dashboard totals, seven-day activity, lead distribution charts, and a recent-leads table.

### Lead priority rules

Classification is rule based so it is predictable and easy to explain:

- **Hot:** the enquiry mentions urgency, a quotation or quote, pricing, a purchase, a demo, or readiness to proceed.
- **Cold:** the enquiry explicitly signals low or delayed intent, such as `just browsing`, `no rush`, or `maybe later`.
- **Warm:** enquiries that do not match either group.

## Project layout

```text
LeadFlow/
├── app.py                 # Flask routes, login, and session checks
├── database.py            # SQLite storage, lead classification, dashboard stats
├── leads.db               # Local SQLite data file (created automatically)
├── modules/
│   └── chatbot.py         # NVIDIA API client
├── templates/
│   ├── index.html         # Public landing page
│   ├── login.html         # Admin login
│   └── admin.html         # Protected dashboard
├── static/
│   ├── css/style.css
│   └── js/
│       ├── script.js
│       └── dashboard.js
├── test_ai.py
├── test_database.py
└── requirements.txt
```

## Run locally

Use Python 3.10 or newer.

1. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root. Keep your real values private:

   ```dotenv
   NVIDIA_API_KEY=your_nvidia_api_key
   NVIDIA_MODEL=openai/gpt-oss-20b
   FLASK_SECRET_KEY=generate_a_long_random_secret
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=choose_a_strong_password
   ```

   The app requires all three Flask/admin settings. `.env` is excluded by `.gitignore`; do not commit it or paste its values into issues or screenshots. Use a strong admin password anywhere other people can reach the app.

4. Start the app:

   ```powershell
   python app.py
   ```

5. Open <http://127.0.0.1:5000>. Use the admin credentials configured in `.env` to sign in at `/login`.

The app creates `leads.db` on startup and adds the lead-status column to an older database without deleting its rows. Keep a backup before making manual database changes. `test_database.py` inserts a sample lead into the configured database; run it only when you want that record added.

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

## Deployment notes

The project is currently configured for local Flask development. Before exposing it publicly, set `FLASK_DEBUG=false`, use a strong unique `FLASK_SECRET_KEY` and admin password, and provide the environment variables through the hosting provider's secret settings. The dashboard chart library is loaded from a CDN, so charts require network access. A local SQLite file may not persist on hosts with ephemeral storage; use a persistent disk or a managed database for a hosted version.

The included login is suitable for a small demonstration. A public production deployment should also add login rate limiting, stronger credential storage, monitoring, backups, and a production WSGI server.
