# Chit Fund Management System 💰

A comprehensive, full-stack application for managing Chit Funds, designed for both **Organizers** and **Members**. This system streamlines the traditional chit fund process with digital tracking, automated calculations, and secure user management.

## 🚀 Features

### For Organizers
- **Dashboard**: Real-time overview of all active chits, collection status, and monthly summaries.
- **Chit Management**: Create new chits from templates (e.g., 1 Lakh Chit, 50k Chit).
- **Member Management**: Add members to chits, track their payment status, and manage verified profiles.
- **Financial Tracking**: Track expected vs. collected amounts for every month.
- **Digital Payments**: Mark payments as received and track defaulters.

### For Members
- **My Chits**: View all chits you participate in.
- **Transparency**: See complete payout history, upcoming dates, and total contribution.
- **Financial Summary**: Track how much you've paid, received (dividends), and what is due.
- **Profile**: Manage your personal and banking details.

## 🛠️ Tech Stack

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python) - High performance, easy to learn.
- **Database**: [SQLModel](https://sqlmodel.tiangolo.com/) (SQLite for dev) - SQL database interactions.
- **Authentication**: JWT (JSON Web Tokens) with `bcrypt` password hashing.
- **Tooling**: `uvicorn` (ASGI server).

### Frontend
- **Framework**: [React](https://react.dev/) with [TypeScript](https://www.typescriptlang.org/).
- **Build Tool**: [Vite](https://vitejs.dev/) - Blazing fast local dev server.
- **Styling**: [Tailwind CSS](https://tailwindcss.com/) - Utility-first CSS framework.
- **Icons**: `lucide-react`.
- **Navigation**: `react-router-dom`.

## 🏁 Quick Start Guide

### Prerequisites
- Python 3.8+
- Node.js & npm

### 1. Setup Backend
```bash
cd backend
# Create virtual environment
python -m venv venv
# Activate it (Windows)
.\venv\Scripts\activate
# Install requirements
pip install -r requirements.txt
# Run Server
python -m uvicorn app.main:app --reload
```
Server runs at: `http://127.0.0.1:8000`  
Docs available at: `http://127.0.0.1:8000/docs`

### 2. Setup Frontend
```bash
cd frontend
# Install dependencies
npm install
# Run Dev Server
npm run dev
```
App runs at: `http://localhost:5173`

## 🔑 Default Login Credentials
(For testing purposes)

| Role | Email | Password |
|------|-------|----------|
| **Organizer** | `organizer@example.com` | `password123` |
| **Member** | `member@example.com` | `password123` |

## 📁 Project Structure

```
chit_management/
├── backend/            # FastAPI Server
│   ├── app/            # Application Logic (Auth, Models, Routes)
│   ├── dev.db          # Local Database
│   └── requirements.txt
└── frontend/           # React Application
    ├── src/
    │   ├── components/ # Reusable UI Widgets
    │   ├── context/    # Global State (Auth)
    │   └── pages/      # Application Screens
    └── package.json
```
