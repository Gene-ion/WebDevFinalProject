# GeneSpace

A privacy-focused social media app (Web Development final project).

Stack: HTML, CSS, JavaScript (Axios), FastAPI, SQLModel, SQLite, JWT.

## How to run (Windows)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m uvicorn app.main:app --reload

Open http://127.0.0.1:8000 (API docs: http://127.0.0.1:8000/docs).
Do not open the HTML files by double-clicking.

## Authentication (who are you?)
Passwords are salted and hashed (PBKDF2). Login returns a JWT that lasts 2 hours.

## Authorization (what can you do?)
Only logged-in users can see and create posts. Only the owner can edit or delete a post (others get 403).

## Routes
| Method | Path | Login needed |
|---|---|---|
| POST | /api/signup | No |
| POST | /api/login | No |
| GET | /api/me | Yes |
| GET, POST | /api/posts | Yes |
| PUT, DELETE | /api/posts/{id} | Yes, owner only |

## Files
- app/main.py: database, login, and API routes
- index.html, pages/: screens
- src/: CSS and JavaScript

## Group members
- (add names)
