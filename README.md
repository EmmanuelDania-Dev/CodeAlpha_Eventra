# CodeAlpha Eventra – Event Registration API

CodeAlpha Eventra is a Django REST Framework-based API for managing events and attendee registrations.

The platform allows event organisers to create and manage events, while authenticated users can browse available events, register for events, cancel their registrations, and view their registration history.

## Features

- **User Authentication:** Secure user authentication using JSON Web Tokens (JWT).
- **User Registration:** Allows new users to create accounts.
- **Event Management:** Organisers can create events and manage event information.
- **Event Discovery:** Public access to event listings and individual event details.
- **Event Registration:** Authenticated users can register for available events.
- **Registration Management:** Users can view and cancel their own registrations.
- **Capacity Management:** Prevents registrations when an event reaches its capacity.
- **Duplicate Prevention:** Prevents users from registering for the same event more than once.
- **Data Validation:** Validates event dates, capacity, and registration status.
- **Database Constraints:** Enforces important data integrity rules at the database level.
- **API Documentation:** Interactive Swagger UI and ReDoc documentation.
- **PostgreSQL Database:** Persistent relational data storage.

## Technologies Used

- **Python 3.14**
- **Django 5.2**
- **Django REST Framework**
- **PostgreSQL**
- **Django REST Framework Simple JWT**
- **drf-spectacular** – OpenAPI schema generation
- **drf-spectacular-sidecar** – Swagger UI and ReDoc assets
- **python-dotenv** – Environment variable management

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/EmmanuelDania-Dev/CodeAlpha_Eventra.git
cd codealpha_eventra
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your PostgreSQL database credentials:

```env
DB_NAME=eventra_db
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

Make sure PostgreSQL is running and that the database specified by `DB_NAME` exists.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create a superuser (optional)

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

## API Documentation

Eventra provides interactive API documentation through Swagger UI and ReDoc.

Once the development server is running, access the documentation at:

- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema:** `http://127.0.0.1:8000/api/schema/`

## API Endpoints

All endpoints are prefixed with `http://127.0.0.1:8000`.

### Authentication and Accounts

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| POST | `/api/accounts/register/` | Public | Register a new user account |
| POST | `/api/token/` | Public | Obtain JWT access and refresh tokens |
| POST | `/api/token/refresh/` | Refresh token | Obtain a new access token |

### Event Management

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/api/events/` | Public | Retrieve all available events |
| GET | `/api/events/{id}/` | Public | Retrieve details of a specific event |
| POST | `/api/events/create/` | Organiser | Create a new event |
| POST | `/api/events/{event_id}/register/` | Authenticated | Register for an event |

### Registration Management

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/api/events/my-registrations/` | Authenticated | View the current user's registrations |
| POST | `/api/events/registrations/{id}/cancel/` | Authenticated | Cancel a registration belonging to the current user |

## Authentication

Eventra uses JSON Web Token (JWT) authentication.

To access protected endpoints, include the access token in the request header:

```http
Authorization: Bearer <your_access_token>
```

Use the token obtain endpoint to receive your access and refresh tokens.

When the access token expires, use the refresh endpoint with your refresh token to obtain another access token.

## Important API Rules

- Only users with organiser privileges can create events.
- Users must be authenticated to register for events.
- Users cannot register for the same event more than once.
- Registration is rejected when an event reaches its capacity.
- Users can only cancel their own registrations.
- Cancelled registrations cannot be cancelled again.
- Event end dates must be later than start dates.
- Event capacity must be greater than zero.
- Registration status must be either `confirmed` or `cancelled`.

## Database Integrity

Eventra uses PostgreSQL constraints to enforce important data rules:

- Event end dates must be later than start dates.
- Event capacity must be greater than zero.
- Registration status must be either `confirmed` or `cancelled`.
- Each attendee can only have one registration per event.

## Running Tests

Run the project's automated test suite with:

```bash
python manage.py test
```

The current test suite contains **17 passing tests** covering authentication, event management, registration workflows, cancellation, permissions, and data validation.

## Project Purpose

This project was developed as part of the **CodeAlpha Backend Development Internship** to demonstrate practical backend development skills, REST API design, authentication, database management, validation, and automated testing.

## Author

**Emmanuel Dania**

GitHub: [EmmanuelDania-Dev](https://github.com/EmmanuelDania-Dev)