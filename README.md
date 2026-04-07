# Employee Reimbursement System (ERS) – Backend

A secure and scalable backend service for managing employee reimbursements.  
Built using **Django**, **Django REST Framework**, **Simple JWT**, and **django-environ**.

---

## Overview

The **Employee Reimbursement System (ERS)** backend handles authentication, user management, and reimbursement workflow logic.  
It includes JWT-based auth, admin-level controls, and user self-service APIs.

---

## Tech Stack

| Component | Technology |
|----------|------------|
| Language | Python 3.13 |
| Framework | Django 5 |
| API Layer | Django REST Framework |
| Authentication | Simple JWT |
| Environment Config | django-environ |
| Documentation | drf-spectacular |
| CORS | django-cors-headers |
| Testing | pytest |

---

## Key Features

### Authentication
- JWT access & refresh tokens
- Token refresh endpoint
- Token blacklist on logout
- Last login auto-update

### User Management
- Custom user model
- Admin-managed user CRUD
- Logged-in user profile endpoint (`/me`)
- Change password endpoint
- Role-based protections

---

## Installation

### 1. Clone the repository
```bash
git clone git@github.com:tanmayrathi-gkmit/ers-backend.git
cd ers-backend
```
### 2. Create a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```
### 3. Install dependencies
```bash
pip install -r requirements.txt
```
### 4. Create environment file
```bash
cp .env.example .env
```
### 5. Run migrations
```bash
python manage.py migrate
```
### 6. Create an admin user
```bash
python manage.py createsuperuser
```
### 7. Start development server
```bash
python manage.py runserver
```

---

## Environment Variables
`.env.example`
```
SECRET_KEY=your_django_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# Database (django-environ)
DATABASE_URL=postgres://user:password@localhost:5432/ers_db

# CORS
CORS_ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

## API Endpoints

### Auth Endpoints
| Method | Endpoint                   | Description                      |
| ------ | -------------------------- | -------------------------------- |
| POST   | `/api/auth/login/`         | Login & generate JWT tokens      |
| POST   | `/api/auth/logout/`        | Logout & blacklist refresh token |
| POST   | `/api/auth/token/refresh/` | Refresh access token             |

### User Endpoints
| Method | Endpoint                      | Description                        |
| ------ | ----------------------------- | ---------------------------------- |
| GET    | `/api/users/`                 | List all users *(Admin only)*      |
| POST   | `/api/users/`                 | Create a new user *(Admin only)*   |
| GET    | `/api/users/{id}/`            | Retrieve a user *(Admin only)*     |
| PATCH  | `/api/users/{id}/`            | Update user *(Admin only)*.        |
| DELETE | `/api/users/{id}/`            | Delete user *(Admin only)*         |
| POST   | `/api/users/change_password/` | Change password for logged-in user |
| GET    | `/api/users/me/`              | Get logged-in user's profile       |

### API Documentation
Auto-generated through drf-spectacular:
* Swagger UI : `/api/schema/swagger-ui/`
* ReDoc : `/api/schema/redoc/`
* OpenAPI JSON : `/api/schema/`

---

## Running Tests
```bash
pytest
```
Includes tests for:
* Authentication
* User permissions
* Token behavior
* CRUD operations

---

