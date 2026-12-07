# AI NAKSHA 2.1
**Smart Career Recommendation & Intelligent Study Planner** - *One Platform. Every Student. Every Career. Every Dream.*

## Quick start (Windows)
1. Install **Python 3.10+** (tick "Add to PATH") and **Node.js 18+**.
2. Double-click **INSTALL.bat** (needs internet; takes a few minutes).
3. Double-click **START.bat**. The browser opens at https://ainaksha.lovable.app.
4. (Optional) Double-click **SET_API_KEY.bat** to connect real AI, then run START.bat again. Run **CHECK_COPILOT.bat** any time to see why Copilot is or is not using real AI.

## Demo accounts (password `Demo@123`)
| Role | Email |
|---|---|
| Student A, Class 10 | student.a@naksha.demo |
| Student B, Intermediate MPC | student.b@naksha.demo |
| Student C, B.Tech CSE AI&ML | student.c@naksha.demo |
| Teacher | teacher@naksha.demo |
| Parent (linked to Student A) | parent@naksha.demo |
| Admin | admin@naksha.demo |

## What is real, algorithmic, or demo
| Feature | Type |
|---|---|
| Login, registration, JWT sessions, PBKDF2 password hashing, role-based access | Real |
| Career matching (40% interest, 35% skills, 25% marks) with reasons | Deterministic algorithm |
| Skill gap, What-If simulator, Future-Ready score, risk alerts, study plan, Study Recovery, XP/streaks/badges | Deterministic algorithm |
| Interview scoring | Rule-based rubric (plus LLM feedback if key set) |
| Learning Copilot | **Real LLM** when `ANTHROPIC_API_KEY` is set; otherwise **built-in offline notes** (Java, C++, Python, ML basics, plus a line-by-line code explainer and a quick bug checker), labelled in the UI. Topics outside the built-in notes get a plain demo template |
| Practice test questions | Demo bank (Python, Java, C++, Mathematics, Machine Learning) |
| Future Radar demand charts, admin "user growth" | **Illustrative sample data**, labelled in the UI |
| Salaries | Illustrative INR ranges, not live market data |
| Forgot password | Demo mode: reset code is shown on screen (no email server) |
| Resource links | Well-known root sites only; no invented course links |

## Enable real AI
Double-click **SET_API_KEY.bat**, paste your key, then restart START.bat. (Or edit `.env` yourself: the file must be named exactly `.env`, and the line must be `ANTHROPIC_API_KEY=your_key` with no spaces or quotes.)
The Copilot page then shows "Real AI connected". Run **CHECK_COPILOT.bat** if it does not.

## Java and C++
Java and C++ are real skills (skill gap, what-if, onboarding sliders), have three career paths (Java Developer, C++ Developer, Game Developer), learning links, practice quizzes, interview questions, project ideas, and Copilot modes **Explain code** and **Find bugs**.

## Structure
`backend/` FastAPI + SQLAlchemy (SQLite, set `DATABASE_URL` for PostgreSQL) · `ai_engine/` career data + algorithms + LLM client · `frontend/` React + Vite + TypeScript + Tailwind + Recharts · `database/` SQLite file · `scripts/` helpers (`reset_database.bat`, `set_key.py`).
API docs: http://127.0.0.1:8000/docs while running. See `documentation/API.md`.

## Known limitations (be upfront at the demo)
- The AI engine and Copilot logic were tested, and every Python and TypeScript file was syntax-checked, but the full stack (backend + frontend together) was not run end to end before packaging. If INSTALL/START shows an error, send it back and it can be fixed quickly.
- Not included yet: separate Career Comparison and Exam pages beyond what is inside Career Discovery / Exam Prep, assignment submission by students, file upload beyond .txt/.md, PDF analysis, learning-style adaptation, real-time notifications.
- The leaderboard shows only opted-in students by first name.

## Hackathon highlights
Explainable (not black-box) recommendations · gentle risk alerts · one-tap Study Recovery · trilingual UI (EN/HI/TE) · voice input and read-aloud · honest labelling of AI vs algorithm vs demo data · privacy-aware role portals.
