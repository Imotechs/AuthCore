# AuthCore

[![Python](https://img.shields.io/badge/Python-3.13+-blue?logo=python&logoColor=white)]()
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)]()
[![DRF](https://img.shields.io/badge/DRF-3.17-A30000?logo=django&logoColor=white)]()
[![JWT](https://img.shields.io/badge/JWT-SimpleJWT-000000?logo=jsonwebtokens&logoColor=white)]()
[![Postgres](https://img.shields.io/badge/PostgreSQL-Prod-4169E1?logo=postgresql&logoColor=white)]()
[![License](https://img.shields.io/badge/License-MIT-green)]()

---

## What This Is

A backend that handles authentication and authorization from scratch — no Django Groups, no django-guardian, no cookie-cutter auth. Users sign up, log in with email + password, get JWT tokens, and every request is checked against a custom RBAC table structure I designed. The whole thing runs through DRF with a few custom permission classes.

Everything is documented below with screenshots from the API index page.

---

## Quick Start

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Open `http://localhost:8000/` — there's a page listing every endpoint.

---

## How It Works

### Auth Flow

1. User registers at `/api/auth/register/` — sends email, password (hashed immediately), names
2. Logs in at `/api/auth/login/` — gets back an access token (30 min) and a refresh token (24h)
3. Every subsequent request carries `Authorization: Bearer <token>` in the header
4. A custom `ActiveUserAuthentication` class (extends SimpleJWT's) checks that the user isn't soft-deleted on every single request — not just at login
5. Logout blacklists the refresh token so it can't be reused
6. Deleting your account sets `is_active = False`, timestamps the deletion, and blacklists every outstanding token for that user

### RBAC Model

Instead of Django's built-in Permission model, I built five tables:

| Table | Holds |
|---|---|
| `access_resource` | Things you can protect — Product, Order, Document, etc. |
| `access_action` | Verbs — create, read, update, delete, manage |
| `access_role` | Job functions — admin, manager, editor, viewer |
| `access_permission` | The bridge: (Role × Resource × Action) tuples |
| `access_user_role` | Who has which role |

A permission check works like this: the user has roles → those roles have permissions → we check if any permission matches `(resource_codename, action_codename)`. If the user is a superuser, everything passes. If their role has `manage` on a resource, that acts like a wildcard for any action on it.

There's a full admin CRUD API for managing all of this — create resources, define actions, build roles, wire up permissions, assign users to roles. Only users with the `admin` role (or superusers) can touch these endpoints.

---

## Endpoints

### Authentication

| Method | Endpoint | Auth | What it does |
|---|---|---|---|
| POST | `/api/auth/register/` | No | Create account (email, password, password_confirm, first_name, last_name, patronymic) |
| POST | `/api/auth/login/` | No | Get JWT tokens |
| POST | `/api/auth/logout/` | Yes | Kill the refresh token |
| POST | `/api/auth/refresh/` | No* | Get a new access token |
| GET | `/api/auth/profile/` | Yes | See your profile |
| PATCH | `/api/auth/profile/` | Yes | Edit your name fields |
| DELETE | `/api/auth/profile/` | Yes | Soft-delete yourself |

### Admin (RBAC Management)

Full CRUD on resources, actions, roles, permissions, and user-role assignments. Every endpoint requires the `admin` role. The router pattern is identical for all five:

```
GET    /api/admin/resources/          → list
POST   /api/admin/resources/          → create
GET    /api/admin/resources/{id}/     → detail
PUT    /api/admin/resources/{id}/     → full update
PATCH  /api/admin/resources/{id}/     → partial update
DELETE /api/admin/resources/{id}/     → delete
```

Same goes for `/api/admin/actions/`, `/api/admin/roles/`, `/api/admin/permissions/`, and `/api/admin/user-roles/`.

### Mock Business Objects

These are static-data views that simulate real endpoints. They exist purely to demonstrate the permission system — if your role doesn't have `read` on the resource, you get a 403.

| Method | Endpoint | Required Permission |
|---|---|---|
| GET | `/api/mock/products/` | product:read |
| GET | `/api/mock/orders/` | order:read |
| GET | `/api/mock/documents/` | document:read |
| GET | `/api/mock/reports/` | report:read |

---

## Screenshots

Here's the API index page showing all implemented routes:

### Authentication Endpoints

![Auth APIs](/screenshots/authapis.png)

### RBAC Manager Endpoints

![RBAC Manager APIs](screenshots/rbcmanager_APIs.png)

### Mock Business Objects & Test Accounts

![Mock Business and Test Accounts](screenshots/mock_business_and_test_accounts.png)

---

## Test Accounts

These are pre-seeded so you can jump right in:

| Email | Password | Can do |
|---|---|---|
| admin@test.com | Admin123! | Everything — all resources, all actions, admin panel |
| manager@test.com | Manager123! | CRUD on products and orders; edit documents and reports |
| editor@test.com | Editor123! | Create and edit products and documents; read orders and reports |
| viewer@test.com | Viewer123! | Read-only on products, orders, documents, reports |
| inactive@test.com | Inactive123! | Can't log in — soft-deleted demo account |

---

## Project Layout

```
pythonTest/
├── config/               settings, urls, wsgi
├── apps/
│   ├── users/            auth — register, login, logout, profile
│   ├── access_control/   rbac — models, admin crud, permission class
│   └── mock_business/    demo endpoints with static data
├── screenshots/          api index page images
├── planning.md           full design doc (gitignored)
├── requirements.txt
└── manage.py
```
