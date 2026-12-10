<div align="center">

# FinTracker

**A personal finance tracker built with FastAPI and MySQL**

Manage multiple accounts, import bank statements, convert currencies with live rates, and generate monthly PDF reports, all in one place.

[![CI/CD](https://github.com/singhabhiav-21/financial_Tracker/actions/workflows/cicd.yml/badge.svg)](https://github.com/singhabhiav-21/financial_Tracker/actions/workflows/cicd.yml)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat&logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=flat&logo=chartdotjs&logoColor=white)
![Render](https://img.shields.io/badge/Deployed-Render-46E3B7?style=flat&logo=render&logoColor=white)

[**Live Demo**](https://fintracker-kw1h.onrender.com) · [Getting Started](#getting-started) · [API](#api-reference) · [Roadmap](#roadmap)

<img width="2048" height="1150" alt="FinTracker dashboard" src="https://github.com/user-attachments/assets/4ff440ac-4b4a-466c-8469-d8c7624cb669" />

</div>

> [!TIP]
> **Try the demo without signing up:** log in at [fintracker-kw1h.onrender.com](https://fintracker-kw1h.onrender.com) with
> **Email:** `dummyaccount@mail.com` · **Password:** `DemoPass1!`
>
> The demo runs on Render's free tier, so the first request may take a few seconds while the server wakes up.

---

## Table of Contents

- [About](#about)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Security](#security)
- [API Reference](#api-reference)
- [Database Design](#database-design)
- [Testing](#testing)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)

---

## About

FinTracker is a web-based personal finance tracker. I built it as a personal project to explore backend architecture, secure data handling and real-world deployment constraints.

**What this project demonstrates:**

- RESTful API design with FastAPI
- Hand-written SQL and a custom DAO architecture
- Session-based authentication
- CSV data processing
- PDF generation
- External API integration
- Frontend data visualization
- Containerization, CI and cloud deployment

---

## Features

<table>
<tr>
<td width="50%" valign="top">

### Dashboard
- Account balance overview with currency conversion
- Weekly income vs expense charts (configurable range)
- Recent transaction history
- Summary statistics for balances, income and expenses

</td>
<td width="50%" valign="top">

### Account Management
- Multiple account types (savings, current, stocks, crypto, etc.)
- Multi-currency account support
- Update balance, currency and platform
- Secure deletion with password confirmation

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Transactions
- Add, edit and delete transactions
- Category-based organization
- Date-based filtering and search
- Duplicate detection using transaction hashing

</td>
<td width="50%" valign="top">

### CSV Import
- Bulk import from bank statements
- Flexible column mapping for common CSV formats
- Automatic duplicate prevention
- File validation and controlled parsing

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### Monthly PDF Reports
Summary metrics for income and expenses · Daily income vs expense charts · Merchant spending overview · Full transaction listings

</td>
</tr>
</table>

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | **FastAPI** (REST API, validation, async endpoints) · **Starlette** (sessions, middleware, static files) |
| **Database** | **MySQL** with connection pooling · **mysql-connector-python** with parameterized queries · custom **DAO layer** separating API logic from database access |
| **Data & Reports** | **Pandas** (aggregation and analysis) · **ReportLab** (PDF generation) · **Requests** (exchange rate API) |
| **Frontend** | Vanilla JavaScript · **Chart.js** · HTML5 / CSS3, served via FastAPI `StaticFiles` and `FileResponse` |
| **DevOps** | **Docker** & Docker Compose · **GitHub Actions** CI (runs the test suite against MySQL) |
| **Hosting** | **Render** (backend) · **Filess.io** (managed MySQL) |

---

## Architecture

```text
┌──────────────────┐   REST + session cookie   ┌──────────────────┐        ┌───────────┐
│     Frontend     │ ────────────────────────► │  FastAPI routers │ ─────► │ DAO layer │
│ HTML · JS ·      │                           └──────────────────┘        └─────┬─────┘
│ Chart.js         │                              │            │                 │
└──────────────────┘                              ▼            ▼                 ▼
                                   ┌──────────────────┐  ┌───────────────┐  ┌─────────┐
                                   │ Report generator │  │ Exchange rate │  │  MySQL  │
                                   │ Pandas·ReportLab │  │    service    │  └─────────┘
                                   └──────────────────┘  └───────┬───────┘
                                     (reads via DAO)             │ cached 12h
                                                                 ▼
                                                       exchangerate-api.com
```

<details>
<summary><b>Project structure</b></summary>

```text
financial_Tracker/
├── main.py                 # App entry point, middleware, page routes
├── dependencies.py         # Shared FastAPI dependencies (current user)
├── routers/                # API endpoints (auth, accounts, transactions, ...)
├── models/                 # Pydantic request/response models
├── databaseDAO/            # Database access layer + tests
│   ├── sqlConnector.py     # Connection pool and transaction helper
│   ├── Account/            # Account queries
│   ├── Category/           # Category queries
│   ├── transaction/        # Transactions, CSV import, budget monitor
│   └── test/               # Pytest suite
├── Visuals/                # Charts, exchange rates, PDF reports
├── frontend/
│   ├── templates/          # HTML pages
│   └── static/             # CSS and JavaScript
├── budget_db.sql           # Database schema
├── Dockerfile
└── docker-compose.yml
```

</details>

---

## Getting Started

### Option 1: Docker (recommended)

**Prerequisites:** [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)

```bash
git clone https://github.com/singhabhiav-21/financial_Tracker.git
cd financial_Tracker

# 1. Create a .env file (see Environment Variables below)
# 2. Build and start the app and database
docker compose up --build
```

On first run, load the database schema into the MySQL container:

```bash
docker compose exec -T mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < budget_db.sql
```

The app runs at **http://localhost:8000**.

```bash
docker compose down          # stop
docker compose down -v       # stop and wipe the database
```

### Option 2: Run locally

**Prerequisites:** Python 3.10+ and a running MySQL instance

```bash
git clone https://github.com/singhabhiav-21/financial_Tracker.git
cd financial_Tracker
pip install -r requirements.txt
mysql -u <user> -p <database> < budget_db.sql
```

Create a `.env` file (see below) and set `DB_HOST` to your local MySQL host (e.g. `localhost`), then start the server:

```bash
uvicorn main:app --reload
```

The app runs at **http://localhost:8000**.

---

## Environment Variables

| Variable | Required | Description |
|---|:---:|---|
| `SECRET_KEY` | Yes | Key used to sign session cookies |
| `DB_HOST` | | MySQL host (default `mysql`, the Docker Compose service name) |
| `DB_PORT` | | MySQL port (default `3306`) |
| `DB_USER` | Yes* | MySQL user (falls back to `MYSQL_USER`) |
| `DB_PASSWORD` | Yes* | MySQL password (falls back to `MYSQL_PASSWORD`) |
| `DB_NAME` | Yes* | Database name (falls back to `MYSQL_DB`) |
| `DB_POOL_SIZE` | | Connection pool size (default `1`) |
| `MYSQL_PASSWORD`, `MYSQL_DB` | Docker only | Root password and database name for the MySQL container |

\* Set either the `DB_*` variable or its `MYSQL_*` fallback. With Docker Compose the app connects as `root`, so set `DB_USER=root`.

<details>
<summary><b>Example <code>.env</code> for Docker Compose</b></summary>

```env
SECRET_KEY=change-me-to-a-long-random-string
DB_USER=root
DB_PASSWORD=your-db-password
DB_NAME=fintracker
MYSQL_PASSWORD=your-db-password
MYSQL_DB=fintracker
```

</details>

---

## Security

- **Password hashing with bcrypt.** Accounts created before the switch from salted SHA-256 are re-hashed with bcrypt automatically on their next login
- **Session-based authentication** with signed cookies
- **Protected password changes:** they require an active session and the current password
- **Rate limiting** on login and password-change attempts (5 attempts per 15 minutes)
- **Parameterized SQL queries** to prevent SQL injection
- **File upload validation** (type and size checks)

> [!NOTE]
> These security mechanisms are implemented for educational purposes and are not intended for production financial systems.

---

## API Reference

<details>
<summary><b>Authentication</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/register` | Create an account |
| `POST` | `/login` | Log in and start a session |
| `POST` | `/logout` | End the session |
| `GET` | `/auth/status` | Check whether the session is authenticated |
| `GET` | `/me` | Current user's ID and email |
| `PUT` | `/update-user` | Update name or email |
| `PUT` | `/update-password` | Change password (requires login) |

</details>

<details>
<summary><b>Accounts</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/accounts` | List accounts |
| `GET` | `/accounts/{id}` | Get one account |
| `POST` | `/accounts` | Create an account |
| `PUT` | `/accounts/{id}` | Update an account |
| `DELETE` | `/accounts/{id}` | Delete an account (password confirmation) |

</details>

<details>
<summary><b>Transactions</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/transactions` | List transactions |
| `GET` | `/transactions/{id}` | Get one transaction |
| `POST` | `/transactions` | Create a transaction |
| `PUT` | `/transactions/{id}` | Update a transaction |
| `DELETE` | `/transactions/{id}` | Delete a transaction |

</details>

<details>
<summary><b>CSV Import</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/import-csv` | Import transactions from a bank statement CSV |

</details>

<details>
<summary><b>Currency</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/currency/rates` | Current exchange rates |
| `GET` | `/api/currency/dashboard` | Dashboard totals in a chosen currency |
| `GET` | `/api/currency/accounts/converted` | Account balances converted to a chosen currency |

</details>

<details>
<summary><b>Reports & Analytics</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/weekly-chart` | Weekly income vs expense data |
| `GET` | `/api/reports` | List generated reports |
| `POST` | `/api/reports/generate` | Generate a monthly PDF report |
| `GET` | `/api/reports/download` | Download a report |
| `DELETE` | `/api/reports/{id}` | Delete a report |

</details>

---

## Database Design

| Table | Purpose |
|---|---|
| **users** | Authentication and profile data |
| **account** | Financial accounts and balances |
| **category** | Transaction categories |
| **transactions** | Transaction records with duplicate detection |
| **budget** | Monthly spending limits per category |
| **reports** | Generated monthly financial summaries |

The full schema is in [`budget_db.sql`](budget_db.sql).

---

## Testing

Tests use **pytest** and run against a real MySQL database. GitHub Actions runs them on every push and pull request to `main`.

```bash
# With a MySQL test database configured in .env
pytest
```

---

## Known Limitations

- Rate limiting is stored in memory, so it resets on restart and is not shared between workers (Redis would be the production choice)
- Render's free tier causes cold starts
- Exchange rates are cached for 12 hours

---

## Roadmap

- [ ] Budget tracking and alerts
- [ ] Syncing transactions to accounts
- [ ] Recurring transactions
- [ ] Export to CSV / Excel
- [ ] Advanced analytics and forecasting

---

<div align="center">

Built by [Abhinav Singh](https://github.com/singhabhiav-21)

If you found this project useful, consider giving it a star!

</div>
