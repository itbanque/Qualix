# Frontend

Initial React + TypeScript frontend scaffold for Qualix.

## Run

1. `cd frontend`
2. `cp .env.example .env`
3. `npm install`
4. `npm run dev`

## Backend wiring

- Default API base URL: `http://localhost:8000`
- Login page posts to `POST /v1/user/email/login`
- Google login links to `GET /v1/user/google/login`
- Bearer token is stored in `localStorage["qualix.authToken"]`

## Current scope

- Root-level frontend app scaffold
- Route-per-page structure under `src/pages`
- Login page wired to backend auth routes
- Org-switching sidebar
- Project card grid for the selected organization
