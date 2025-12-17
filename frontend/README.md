# Frontend - Chit Fund System 🖥️

This directory contains the React application for the Chit Management System. It provides a modern, responsive UI for both Organizers and Members.

## 🛠️ Technology Stack

- **React 18**: Core UI library.
- **TypeScript**: For type safety and better developer experience.
- **Vite**: Next-generation frontend tooling.
- **Tailwind CSS**: For styling components.
- **React Router DOM**: For client-side routing.
- **Lucide React**: For beautiful icons.
- **Axios**: For API requests.

## 🚀 Setup Instructions

### 1. Install Dependencies
Make sure you are in the `frontend` directory.
```bash
npm install
```

### 2. Run Development Server
Start the local development server.
```bash
npm run dev
```
The application will launch at `http://localhost:5173`.

### 3. Build for Production
To create an optimized build for deployment:
```bash
npm run build
```
The output will be in the `dist/` folder.

## 📂 Project Structure

- `src/pages`: 
  - `Login.tsx` / `Signup.tsx`: Authentication pages.
  - `organizer/`: Dashboard, Create Chit, Chit Details for Organizers.
  - `member/`: My Chits, Profile, Member Views.
- `src/components`: 
  - `ui/`: Reusable primitives (Buttons, Cards, Modals).
  - `organizer/`: Specific widgets like `ChitStatusWidget`.
- `src/context/AuthContext.tsx`: Handles global user state (login/logout).
- `src/api.ts`: Centralized Axios configuration.

## 🌈 Key Features

- **Role-Based Access**: Automatically redirects users to `/organizer` or `/member` dashboards based on their role.
- **Real-Time Updates**: Status widgets update instantly when data changes.
- **Secure**: All API calls are protected using JWT tokens stored securely.
