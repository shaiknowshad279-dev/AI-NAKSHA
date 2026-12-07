# API summary (all under /api, Bearer token required except auth)
- POST /auth/register, /auth/login, /auth/forgot, /auth/reset
- GET/PUT /me · POST /assessment · GET /recommendations · GET /careers, /careers/{id}, /careers/compare?ids=a,b · GET /whatif?cid=&add=
- GET /skillgap/{career} · GET /dashboard · GET /leaderboard
- Planner: GET/POST /planner/tasks, PATCH/DELETE /planner/tasks/{id}, POST /planner/generate, POST /planner/recover
- POST /copilot · GET /ai/status · GET /projects · GET /resume · POST /interview/questions, /interview/evaluate
- GET /exams/quiz, GET /exams/analytics, POST /exams/submit · GET /resources · GET /radar
- Teacher: GET /teacher/overview, POST /teacher/assign · Parent: GET /parent/overview
- Admin: GET /admin/stats, GET /admin/users, PUT /admin/users/{id}
Interactive docs: /docs (Swagger UI) when the backend runs.

Copilot: POST /copilot {mode, text, level}. Modes: explain, code, debug, summarize, mcq, practice, flashcards, notes, hint. Response: {source: llm|local|demo, text}.
GET /ai/status -> {llm: true|false, message}. Practice quiz topics: Python, Java, C++, Mathematics, Machine Learning.
