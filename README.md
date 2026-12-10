# FinTracker – Personal Finance Management System
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat&logo=mysql&logoColor=white)
![Render](https://img.shields.io/badge/Deployed-Render-46E3B7?style=flat)

<img width="2048" height="1150" alt="Screenshot 2026-04-14 at 03 45 37" src="https://github.com/user-attachments/assets/4ff440ac-4b4a-466c-8469-d8c7624cb669" />

FinTracker is a web-based personal finance tracker built with FastAPI and MySQL. You can manage multiple accounts, import bank statements from CSV, convert currencies with live exchange rates, and generate monthly PDF reports. I built it as a personal project to explore backend architecture, secure data handling and real-world deployment constraints.

**Live Demo**: [https://fintracker-kw1h.onrender.com]

- Email: dummyaccount@mail.com
- Password: DemoPass1!

## Running with Docker 

**Prerequisites:** [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)
 
```bash
git clone https://github.com/singhabhiav-21/financial_Tracker.git
cd financial_Tracker
# Create a .env file (see "Environment Variables" below)
docker compose up --build
```

On first run, load the database schema into the MySQL container:

```bash
docker compose exec -T mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < budget_db.sql
```

App runs at **http://localhost:8000**.
 
```bash
docker compose down          # stop
docker compose down -v       # stop and wipe the database
```
 
---
 
## Running Locally (Without Docker)
 
### Prerequisites
- Python 3.10+
- A running MySQL instance
```bash
git clone https://github.com/singhabhiav-21/financial_Tracker.git
cd financial_Tracker
pip install -r requirements.txt
mysql -u <user> -p <database> < budget_db.sql
```

Create a `.env` file (see below) and set `DB_HOST` to your local MySQL host (e.g. `localhost`).

```bash
uvicorn main:app --reload
```
 
App runs at **http://localhost:8000**.

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Key used to sign session cookies |
| `DB_HOST` | No | MySQL host (default `mysql`, the Docker Compose service name) |
| `DB_PORT` | No | MySQL port (default `3306`) |
| `DB_USER` | Yes* | MySQL user (falls back to `MYSQL_USER`) |
| `DB_PASSWORD` | Yes* | MySQL password (falls back to `MYSQL_PASSWORD`) |
| `DB_NAME` | Yes* | Database name (falls back to `MYSQL_DB`) |
| `DB_POOL_SIZE` | No | Connection pool size (default `1`) |
| `MYSQL_PASSWORD`, `MYSQL_DB` | Docker only | Root password and database name for the MySQL container |

\* Set either the `DB_*` variable or its `MYSQL_*` fallback. With Docker Compose, the app connects as `root`, so set `DB_USER=root`.

Example `.env` for Docker Compose:

```env
SECRET_KEY=change-me-to-a-long-random-string
DB_USER=root
DB_PASSWORD=your-db-password
DB_NAME=fintracker
MYSQL_PASSWORD=your-db-password
MYSQL_DB=fintracker
```

---

## Key Features

### Dashboard
- Account balance overview with currency conversion
- Weekly income vs expense charts (configurable range)
- Recent transaction history
- Summary statistics for balances, income, and expenses

### Account Management
- Create and manage multiple account types (savings, current, stocks, crypto, etc.)
- Multi-currency account support
- Update account details (balance, currency, platform)
- Secure account deletion with password confirmation

### Transaction Management
- Add, edit, and delete transactions
- Category-based organization
- Date-based filtering and search
- Duplicate transaction detection using transaction hashing

### CSV Import
- Bulk import of transactions from bank statements
- Flexible column mapping for common CSV formats
- Automatic duplicate prevention
- File validation and controlled parsing

### Financial Reports
- Monthly PDF report generation
- Summary metrics for income and expenses
- Daily income vs expense charts
- Merchant spending overview
- Full transaction listings

## Technology Stack

### Backend
- **FastAPI** – REST API development, request validation, async endpoints
- **Starlette** – Session handling, middleware, static file serving
- **MySQL** – Relational database with connection pooling
- **mysql-connector-python** – Direct SQL access using parameterized queries
- **Custom DAO Layer** – Clear separation between API logic and database operations
- **Pandas** – Transaction aggregation and financial analysis
- **ReportLab** – PDF report generation
- **Requests** – External API calls for currency exchange rates

### Authentication & Security
- Password hashing with bcrypt. Accounts created before the switch from salted SHA-256 are re-hashed with bcrypt automatically on their next login
- Session-based authentication with signed cookies
- Password changes require an active session and the current password
- Rate limiting on login and password-change attempts (5 attempts per 15 minutes)
- Parameterized SQL queries to prevent SQL injection
- File upload validation (type and size checks)

**Note:** Security mechanisms are implemented for educational purposes and are not intended for production financial systems.

### Frontend
- Vanilla JavaScript
- Chart.js for data visualization
- HTML5 / CSS3
- FastAPI StaticFiles and FileResponse for frontend delivery

### Deployment
- **Render** – Backend hosting
- **Filess.io** – Managed MySQL database hosting
- **GitHub Actions** – CI pipeline that runs the test suite against MySQL

## Known Limitations
- Rate limiting is stored in memory, so it resets on restart and is not shared between workers (Redis would be the production choice)
- Free tier on Render causes cold starts
- Exchange rates cached for 12 hours

## API Overview

### Authentication
- `POST /login`
- `POST /register`
- `POST /logout`
- `GET /auth/status`
- `GET /me`
- `PUT /update-user`
- `PUT /update-password` (requires login)

### Accounts
- `GET /accounts`
- `GET /accounts/{id}`
- `POST /accounts`
- `PUT /accounts/{id}`
- `DELETE /accounts/{id}`

### Transactions
- `GET /transactions`
- `GET /transactions/{id}`
- `POST /transactions`
- `PUT /transactions/{id}`
- `DELETE /transactions/{id}`

### CSV Import
- `POST /import-csv`

### Currency
- `GET /api/currency/rates`
- `GET /api/currency/dashboard`
- `GET /api/currency/accounts/converted`

### Reports & Analytics
- `GET /api/weekly-chart`
- `GET /api/reports`
- `POST /api/reports/generate`
- `GET /api/reports/download`
- `DELETE /api/reports/{id}`

## Database Design

- **Users** – Authentication and profile data
- **Accounts** – Financial accounts and balances
- **Transactions** – Transaction records with duplicate detection
- **Reports** – Generated monthly financial summaries

## Project Purpose

This project demonstrates:
- RESTful API design with FastAPI
- Manual SQL database interaction and DAO architecture
- Session-based authentication
- CSV data processing
- PDF generation
- External API integration
- Frontend data visualization
- Cloud deployment

## Future Improvements

- Budget tracking and alerts
- Syncing transactions to accounts
- Recurring transactions
- Export to CSV/Excel
- Advanced analytics and forecasting