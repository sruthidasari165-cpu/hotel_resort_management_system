# Integrated Hotel, Resort and Hospitality Operations Management System

A starter Flask + MySQL web application for hotel operations, based on the supplied project documentation.

## Features
- Admin dashboard with room, guest, and booking totals
- Room inventory and room status
- Guest records
- Reservations and basic checkout flow
- Basic room-charge billing summary
- Housekeeping task records
- Restaurant order records
- Staff directory

## Technology
- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Database: MySQL

## Setup

### 1. Install requirements
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure MySQL
Make sure MySQL Server is installed and running. In MySQL Workbench or the MySQL command line, execute `schema.sql`.

### 3. Configure environment
Copy `.env.example` to `.env` and set your MySQL password and a secret key.
For this starter, environment variables are read by the app. Load them into your terminal before running, or install `python-dotenv` and add `load_dotenv()` at the top of `app.py`.

Windows PowerShell example:
```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_mysql_password"
$env:DB_NAME="hotel_management"
```

### 4. Run
```bash
python app.py
```
Open http://127.0.0.1:5000

## Push to GitHub
Create an empty repository on GitHub, then run these commands from this project folder:
```bash
git init
git add .
git commit -m "Initial hotel management system"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

## Notes
This is an academic starter implementation, not a production-ready hotel platform. It does not yet include login/role authorization, payment gateway integration, audit logs, full date-overlap reservation validation, or hardened production configuration. Never commit `.env` or real credentials.
