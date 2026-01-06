# Multi-Tenant Task Management System (Django + DRF)

A **database-per-tenant SaaS backend** built using **Django REST Framework**.  
Each organization is isolated at the **database level**, enforced through **port-based routing**, **JWT authentication**, and **role-based access control**.

This project is **API-only** (no frontend) and designed for **machine tests, interviews, and real-world SaaS backends**.

---

## Features

- JWT Authentication (Register / Login / Logout)
- Database-per-tenant isolation
- Role-based access (Admin / Member)
- Projects & Tasks management
- Task comments & assignment
- Analytics & Reports
- Audit logging + CSV exports
- No frontend (backend-only)

---

## Tech Stack

- Python 3.10+
- Django 4.2
- Django REST Framework
- PostgreSQL
- SimpleJWT

---

# Setup Instructions

## Prerequisites

- Python **3.10+**
- PostgreSQL **14+**
- Git
- Virtualenv

---

## Clone the Repository

```bash
git clone https://github.com/vaisagh-mp/taskmanager.git
cd taskmanager


python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / Mac

# Install Dependencies
pip install -r requirements.txt

# Create PostgreSQL Databases
CREATE DATABASE taskmanager_main;
CREATE DATABASE taskmanager_org_a;
CREATE DATABASE taskmanager_org_b;

# Apply Migrations
python manage.py migrate --database=default
python manage.py migrate --database=org_a
python manage.py migrate --database=org_b


# Create Initial Admin (Main DB)
python manage.py shell

from core.models import Organization, User

org = Organization.objects.create(
    name="Main Organization",
    organization_id="MAIN",
    address="Head Office"
)

User.objects.create_superuser(
    username="admin",
    email="admin@admin.com",
    password="Admin@123",
    organization=org,
    role="admin"
)
exit()

# Running Instructions
Each port maps to a tenant database.

Port	Database	Organization
9000	taskmanager_main	Main
8000	taskmanager_org_a	Org A
7000	taskmanager_org_b	Org B

python manage.py runserver 9000
python manage.py runserver 8000
python manage.py runserver 7000


# Test Credentials

Main (Admin)
URL: http://localhost:9000
Username: admin
Password: Admin@123

Organization A
URL: http://localhost:8000
Username: user_a
Password: Test@123

Organization B
URL: http://localhost:7000
Username: user_b
Password: Test@123



API Documentation
Authentication
Register
POST /api/auth/register/

{
  "username": "user_a",
  "password": "Test@123",
  "email": "a@test.com",
  "role": "admin",
  "phone": "9999999999",
  "organization_id": "ORG_A"
}

Login
POST /api/auth/login/

{
  "username": "admin",
  "password": "Admin@123"
}


Response:

{
  "access": "<JWT_ACCESS>",
  "refresh": "<JWT_REFRESH>",
  "user": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "organization": "MAIN"
  }
}

Logout
POST /api/auth/logout/

{
  "refresh": "<JWT_REFRESH>"
}



# Projects
GET /api/projects/
POST /api/projects/ (Admin only)
PUT /api/projects/{id}/
DELETE /api/projects/{id}/
GET /api/projects/{id}/stats/

# Tasks
GET /api/tasks/
POST /api/tasks/
GET /api/tasks/my-tasks/
PUT /api/tasks/{id}/
DELETE /api/tasks/{id}/
POST /api/tasks/{id}/assign/
POST /api/tasks/{id}/comments/
GET /api/export/tasks/ (CSV)

# Analytics & Reports
GET /api/analytics/dashboard/
GET /api/analytics/user-productivity/

# Audit Logs
GET /api/audit-logs/ (Admin)
GET /api/export/audit-logs/ (CSV, Admin)

