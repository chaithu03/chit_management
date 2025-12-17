# Backend API - Chit Fund System

This directory contains the Python/FastAPI backend for the Chit Management System. It handles data persistence, authentication, and business logic.

## 🛠️ Technology Stack

- **Framework**: FastAPI
- **Database Backend**: SQLModel (SQLite by default, easily swappable to PostgreSQL)
- **Encryption**: `bcrypt` for password hashing, `jose` for JWT tokens.
- **Environment**: Python 3.8+

## 🚀 Setup Instructions

### 1. Create Virtual Environment
It is recommended to use a virtual environment to manage dependencies.
```bash
python -m venv venv
```

### 2. Activate Virtual Environment
**Windows:**
```bash
.\venv\Scripts\activate
```
**Mac/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Server
Use `uvicorn` to run the development server with hot-reloading.
```bash
python -m uvicorn app.main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.

## 📚 API Documentation

FastAPI automatically generates interactive API documentation.
- **Swagger UI**: Visit `http://127.0.0.1:8000/docs` to test endpoints interactively.
- **ReDoc**: Visit `http://127.0.0.1:8000/redoc` for standard documentation.

## 📂 Project Structure

- `app/main.py`: **Entry Point**. Contains API usage, routes, and startup logic.
- `app/auth.py`: **Security**. Handles password hashing, JWT generation, and login/signup routes.
- `app/models.py`: **Database Schema**. Defines Tables (Chit, User, UserProfile, Payout, etc.).
- `dev.db`: SQLite database file (created automatically on first run).

## 🧪 Admin/Dev Tools

We have included scripts to help inspect or seed data during development:
- `seed_templates.py`: Adds default chit templates (e.g., 1 Lakh Chit) to the DB.
- `inspect_users.py`: View all registered users and their roles in the terminal.
