# ICH IT Support Ticketing System

> Internal IT helpdesk system for ICH — built with Python/Flask, SQLAlchemy, and Jinja2 templates.

---

## Features

- Role-based access control (Admin, ICT Officer, Technician, Intern, Staff)
- Asset Register (CRUD for Admins, View/Add for others)
- Ticket creation, assignment, status tracking, and comments
- Admin dashboards with live charts (status, priority, office breakdown, 7-day trend)
- Intern/Technician performance reporting with date filtering
- Printable reports with signature block
- User management — add, suspend, deactivate, reset passwords
- Clear registration success and failure feedback for new users
- Admin-only system log viewer for recent application events and errors
- Brute-force login protection, session security, input sanitization

## Getting Started

### For Windows Users
1. Download the repository.
2. Locate `run_windows.bat` in the project root.
3. Double-click `run_windows.bat`. This will automatically set up a virtual environment, install dependencies, and launch the production server.

### For Linux/macOS Users
```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup environment variables
cp .env.example .env
# Edit .env with your secrets

# 4. Run the production server; it applies migrations before serving requests
python run_production.py
```

Set `PORT` in your `.env` file to choose the starting port (for example, `PORT=8081`).
The launcher prints the actual local and network URLs when the server starts. If the
requested port is already in use, it will select and print the next available port.
On both Windows and Linux/macOS, `run_production.py` runs `flask db upgrade` with its
own Python environment before serving requests. If the migration command fails, the
server does not start.

### Accessing the app from another machine

1. Start the server with `run_windows.bat` on Windows, or `python run_production.py`
   on Linux/macOS.
2. On the other machine, open the exact **Network Access** URL printed by the server.
   It should look like `http://192.168.1.25:8080` — use the actual IP address and port
   shown in the server window, including the `http://` prefix.
3. On Windows, the launcher offers to add or update a firewall rule for that port.
   Accept the prompt and approve the Windows UAC confirmation to allow TCP traffic
   from the local subnet on Private networks only. Keep both machines on the same
   local network. Guest Wi-Fi or router client isolation can still prevent devices
   from reaching each other.

Do not expose the app directly to the public internet by forwarding the port on your
router.

**Default admin credentials:**
- Username: `admin`
- Password: `SystemAdm2n`

> ⚠️ Change the admin password immediately after first login.

## Roles

| Role | Create Tickets | Assign | Manage Users | Asset CRUD |
|---|---|---|---|---|
| ADMIN | ✅ | ✅ | ✅ | ✅ |
| ICT_OFFICER | ❌ | ✅ | ❌ | ❌ |
| TECHNICIAN | ❌ | ❌ | ❌ | ❌ |
| INTERN | ❌ | ❌ | ❌ | ❌ |
| STAFF | ✅ | ❌ | ❌ | ❌ |

## Tech Stack

- **Backend**: Python 3, Flask, Flask-Login, SQLAlchemy, Flask-Migrate, Waitress (Production Server)
- **Database**: SQLite / PostgreSQL / MySQL
- **Frontend**: Jinja2, Tailwind CSS (CDN), Chart.js, Hugeicons
- **Auth**: Werkzeug password hashing (scrypt)

## Project Structure

```
├── app.py              # Main application factory & routes
├── models.py           # Database models
├── seed.py             # Development data seeder
├── run_production.py   # Production WSGI runner (Waitress)
├── run_windows.bat     # Windows production launcher
├── requirements.txt    # Python dependencies
├── static/             # Images
├── templates/          # Jinja2 templates
└── migrations/         # Alembic database migrations
```
