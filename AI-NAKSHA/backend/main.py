import json, re
from datetime import date, datetime, timedelta
from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session
from .database import get_db
from .models import User, Task, Attempt, task_dict
from .auth import hash_password, verify_password, make_token, current_user, require, new_reset_token
from .seed import seed
from ai_engine import engine as AI
from ai_engine.careers import CAREERS, CAREER_MAP, RADAR, OPPORTUNITIES, RES, SKILLS

app = FastAPI(title="AI NAKSHA API", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

@app.on_event("startup")
def startup(): seed()

def user_out(u):
    return dict(id=u.id, name=u.name, email=u.email, role=u.role, lang=u.lang, level=u.level, class_name=u.class_name, goals=u.goals,
                career_target=u.career_target, interests=u.j("interests"), skills=u.j("skills"), subjects=u.j("subjects"), profile=u.j("profile"),
                xp=u.xp, show_leaderboard=u.show_leaderboard, child_email=u.child_email, onboarded=bool(u.j("interests")))

# ---------- auth ----------
class Register(BaseModel):
    name: str = Field(min_length=2, max_length=100); email: str; password: str = Field(min_length=8, max_length=100)
    role: str = "student"; level: str = ""; child_email: str = ""
class Login(BaseModel): email: str; password: str
class Forgot(BaseModel): email: str
class Reset(BaseModel): token: str; password: str = Field(min_length=8, max_length=100)

@app.post("/api/auth/register")
def register(b: Register, db: Session = Depends(get_db)):
    if not EMAIL.match(b.email): raise HTTPException(400, "Enter a valid email address.")
    if b.role not in ("student", "teacher", "parent"): raise HTTPException(400, "Role must be student, teacher or parent.")
    if db.query(User).filter(User.email == b.email.lower()).first(): raise HTTPException(409, "This email is already registered.")
    u = User(name=b.name.strip(), email=b.email.lower(), pw_hash=hash_password(b.password), role=b.role, level=b.level, child_email=b.child_email.lower(),
             profile=json.dumps({"education": b.level, "projects": [], "achievements": []}))
    db.add(u); db.commit()
    return dict(token=make_token(u), user=user_out(u))

@app.post("/api/auth/login")
def login(b: Login, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == b.email.lower().strip()).first()
    if not u or not verify_password(b.password, u.pw_hash): raise HTTPException(401, "Incorrect email or password.")
    if not u.active: raise HTTPException(403, "This account is disabled. Contact your administrator.")
    u.last_login = datetime.utcnow(); db.commit()
    return dict(token=make_token(u), user=user_out(u))

@app.post("/api/auth/forgot")
def forgot(b: Forgot, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == b.email.lower().strip()).first()
    res = dict(message="If this email is registered, a reset code has been created.")
    if u:
        u.reset_token = new_reset_token(); u.reset_exp = datetime.utcnow() + timedelta(minutes=30); db.commit()
        # DEMO MODE: no email server is configured, so the code is returned here. In production, email it instead.
        res["demo_reset_token"] = u.reset_token
    return res

@app.post("/api/auth/reset")
def reset(b: Reset, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.reset_token == b.token, User.reset_token != "").first()
    if not u or not u.reset_exp or u.reset_exp < datetime.utcnow(): raise HTTPException(400, "This reset code is invalid or expired.")
    u.pw_hash = hash_password(b.password); u.reset_token = ""; u.reset_exp = None; db.commit()
    return dict(message="Password updated. You can log in now.")

# ---------- profile ----------
class ProfileIn(BaseModel):
    name: Optional[str] = None; lang: Optional[str] = None; level: Optional[str] = None; goals: Optional[str] = None
    career_target: Optional[str] = None; interests: Optional[List[str]] = None; skills: Optional[dict] = None
    subjects: Optional[dict] = None; profile: Optional[dict] = None; show_leaderboard: Optional[bool] = None
    class_name: Optional[str] = None; child_email: Optional[str] = None

@app.get("/api/me")
def me(u: User = Depends(current_user)): return user_out(u)

@app.put("/api/me")
def update_me(b: ProfileIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    d = b.dict(exclude_none=True)
    if "lang" in d and d["lang"] not in ("en", "hi", "te"): raise HTTPException(400, "Unsupported language.")
    if "career_target" in d and d["career_target"] and d["career_target"] not in CAREER_MAP: raise HTTPException(400, "Unknown career.")
    if "skills" in d:
        d["skills"] = {k: max(0, min(5, int(v))) for k, v in d["skills"].items() if k in SKILLS}
    if "subjects" in d:
        d["subjects"] = {str(k)[:40]: max(0, min(100, int(v))) for k, v in d["subjects"].items()}
    for k in ("interests", "skills", "subjects", "profile"):
        if k in d: setattr(u, k, json.dumps(d[k])); d.pop(k)
    for k, v in d.items(): setattr(u, k, v)
    db.commit(); return user_out(u)

# ---------- careers ----------
def short(c): return dict(id=c["id"], title=c["title"], summary=c["summary"], trend=c["trend"], degrees=c["degrees"], salary_inr_lpa=c["salary_inr_lpa"], interests=c["interests"])

@app.get("/api/careers")
def careers(q: str = "", interest: str = "", u: User = Depends(current_user)):
    out = [c for c in CAREERS if (not q or q.lower() in (c["title"] + c["summary"]).lower()) and (not interest or interest in c["interests"])]
    return [short(c) for c in out]

@app.get("/api/careers/compare")
def compare(ids: str, u: User = Depends(current_user)):
    out = []
    for i in ids.split(",")[:3]:
        c = CAREER_MAP.get(i.strip())
        if c: out.append({**c, "gap": AI.skill_gap(u.j("skills"), c["id"])["total_weeks"], "fit": next(r["score"] for r in AI.recommend(u.j("interests"), u.j("skills"), u.j("subjects"), 0) if r["id"] == c["id"])})
    if len(out) < 2: raise HTTPException(400, "Pick at least two careers to compare.")
    return dict(items=out, salary_note="Salary ranges (LPA, INR) are illustrative: entry / mid / senior. They vary by city, company and skill.")

@app.get("/api/careers/{cid}")
def career(cid: str, u: User = Depends(current_user)):
    if cid not in CAREER_MAP: raise HTTPException(404, "Career not found.")
    return CAREER_MAP[cid]

class Assessment(BaseModel): interests: List[str]; subjects: dict = {}; skills: dict = {}

@app.post("/api/assessment")
def assessment(b: Assessment, u: User = Depends(current_user), db: Session = Depends(get_db)):
    if not b.interests: raise HTTPException(400, "Pick at least one interest.")
    u.interests = json.dumps([i for i in b.interests if i in AI.INTEREST_TAGS])
    if b.subjects: u.subjects = json.dumps({k[:40]: max(0, min(100, int(v))) for k, v in b.subjects.items()})
    if b.skills: u.skills = json.dumps({k: max(0, min(5, int(v))) for k, v in b.skills.items() if k in SKILLS})
    db.commit()
    return dict(recommendations=AI.recommend(u.j("interests"), u.j("skills"), u.j("subjects")), source="algorithm (explainable scoring: 40% interest, 35% skills, 25% aptitude)")

@app.get("/api/recommendations")
def recs(u: User = Depends(current_user)):
    return dict(recommendations=AI.recommend(u.j("interests"), u.j("skills"), u.j("subjects")), source="algorithm (explainable scoring: 40% interest, 35% skills, 25% aptitude)")

@app.get("/api/skillgap/{cid}")
def gap(cid: str, u: User = Depends(current_user)):
    if cid not in CAREER_MAP: raise HTTPException(404, "Career not found.")
    return AI.skill_gap(u.j("skills"), cid)

@app.get("/api/whatif")
def whatif(cid: str, add: str = "", u: User = Depends(current_user)):
    """What-If simulator: how would fit change if the student reached level 3 in extra skills?"""
    sk = dict(u.j("skills"))
    for s in [x for x in add.split(",") if x in SKILLS]: sk[s] = max(sk.get(s, 0), 3)
    before = next(r for r in AI.recommend(u.j("interests"), u.j("skills"), u.j("subjects"), 0) if r["id"] == cid)["score"]
    after = next(r for r in AI.recommend(u.j("interests"), sk, u.j("subjects"), 0) if r["id"] == cid)["score"]
    return dict(before=before, after=after, weeks=3 * len([s for s in add.split(",") if s in SKILLS]))

# ---------- planner ----------
class TaskIn(BaseModel): title: str = Field(min_length=1, max_length=200); subject: str = ""; date: str; minutes: int = 30; priority: int = 2
class PlanIn(BaseModel): days: int = 7; daily_minutes: int = 120; exam_date: Optional[str] = None; replace_future: bool = True

@app.get("/api/planner/tasks")
def tasks(u: User = Depends(current_user), db: Session = Depends(get_db)):
    ts = db.query(Task).filter(Task.user_id == u.id).order_by(Task.date, Task.priority).all()
    return [task_dict(t) for t in ts]

@app.post("/api/planner/tasks")
def add_task(b: TaskIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    try: date.fromisoformat(b.date)
    except ValueError: raise HTTPException(400, "Date must be YYYY-MM-DD.")
    t = Task(user_id=u.id, title=b.title, subject=b.subject, date=b.date, minutes=max(5, min(300, b.minutes)), priority=b.priority)
    db.add(t); db.commit(); return task_dict(t)

@app.post("/api/planner/generate")
def generate(b: PlanIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    today = date.today(); ex = date.fromisoformat(b.exam_date) if b.exam_date else None
    if b.replace_future:
        db.query(Task).filter(Task.user_id == u.id, Task.date >= today.isoformat(), Task.done == False, Task.assigned_by == None).delete()
    new = AI.generate_plan(u.j("subjects"), today, max(1, min(30, b.days)), max(30, min(480, b.daily_minutes)), ex)
    for t in new: db.add(Task(user_id=u.id, **t))
    db.commit(); return dict(created=len(new), source="algorithm (weak subjects get more time)")

@app.patch("/api/planner/tasks/{tid}")
def toggle(tid: int, u: User = Depends(current_user), db: Session = Depends(get_db)):
    t = db.get(Task, tid)
    if not t or t.user_id != u.id: raise HTTPException(404, "Task not found.")
    t.done = not t.done; t.done_at = datetime.utcnow() if t.done else None
    u.xp = max(0, u.xp + (t.minutes // 5 * 2 if t.done else -(t.minutes // 5 * 2)))
    db.commit(); return dict(task=task_dict(t), xp=u.xp)

@app.delete("/api/planner/tasks/{tid}")
def del_task(tid: int, u: User = Depends(current_user), db: Session = Depends(get_db)):
    t = db.get(Task, tid)
    if not t or t.user_id != u.id: raise HTTPException(404, "Task not found.")
    db.delete(t); db.commit(); return dict(ok=True)

@app.post("/api/planner/recover")
def recover(u: User = Depends(current_user), db: Session = Depends(get_db)):
    """Study Recovery: move missed tasks to upcoming days, max 180 minutes per day."""
    today = date.today()
    missed = db.query(Task).filter(Task.user_id == u.id, Task.done == False, Task.date < today.isoformat()).order_by(Task.priority).all()
    load = {}
    for t in db.query(Task).filter(Task.user_id == u.id, Task.date >= today.isoformat()).all(): load[t.date] = load.get(t.date, 0) + t.minutes
    for t in missed:
        d = today
        while load.get(d.isoformat(), 0) + t.minutes > 180: d += timedelta(days=1)
        t.date = d.isoformat(); load[t.date] = load.get(t.date, 0) + t.minutes
    db.commit(); return dict(moved=len(missed))

# ---------- dashboard ----------
def student_stats(u, db):
    today = date.today(); ts = [task_dict(t) for t in db.query(Task).filter(Task.user_id == u.id).all()]
    st = AI.streak(ts, today); done = sum(1 for t in ts if t["done"])
    week = []
    for i in range(6, -1, -1):
        d = (today - timedelta(days=i)).isoformat(); day = [t for t in ts if t["date"] == d]
        week.append(dict(day=d[5:], planned=sum(t["minutes"] for t in day), completed=sum(t["minutes"] for t in day if t["done"])))
    consistency = round(100 * sum(1 for w in week if w["completed"] > 0) / 7)
    return dict(xp=u.xp, level=u.xp // 200 + 1, next_level_xp=(u.xp // 200 + 1) * 200, streak=st, tasks_done=done, tasks_total=len(ts),
                productivity=AI.productivity(ts, today), consistency=consistency, week=week, badges=AI.badges(u.xp, st, done),
                alerts=AI.risk_alerts(u.j("subjects"), ts, today), future_ready=AI.future_ready(u.j("skills")),
                today=[t for t in ts if t["date"] == today.isoformat()])

@app.get("/api/dashboard")
def dashboard(u: User = Depends(current_user), db: Session = Depends(get_db)):
    s = student_stats(u, db)
    s["top_career"] = AI.recommend(u.j("interests"), u.j("skills"), u.j("subjects"), 1)[0] if u.j("interests") else None
    return s

@app.get("/api/leaderboard")
def leaderboard(u: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(User).filter(User.role == "student", User.show_leaderboard == True, User.class_name == u.class_name).order_by(User.xp.desc()).limit(10).all()
    return dict(note="Only students who opted in appear, shown by first name. Rewards focus on effort.", rows=[dict(name=r.name.split()[0], xp=r.xp, you=r.id == u.id) for r in rows])

# ---------- copilot / projects / resume / interview / exam ----------
class CopilotIn(BaseModel): mode: str = "explain"; text: str = Field(min_length=2, max_length=6000); level: str = "simple"
@app.post("/api/copilot")
def copilot(b: CopilotIn, u: User = Depends(current_user)):
    try: return AI.copilot(b.mode, b.text, b.level, u.lang)
    except Exception as e: return dict(source="demo", text="Copilot had a problem (" + type(e).__name__ + ": " + str(e)[:150] + "). Please try again.")

@app.get("/api/ai/status")
def ai_status(u: User = Depends(current_user)):
    ok = AI.llm_available()
    return dict(llm=ok, message="Real AI answers any topic." if ok else "Built-in tutor mode: Java, C++, Python and ML basics work offline. Run SET_API_KEY.bat to connect real AI for any topic.")

@app.get("/api/projects")
def projects(career: str = "", level: str = "", u: User = Depends(current_user)):
    cid = career or u.career_target or "software-developer"
    if cid not in CAREER_MAP: raise HTTPException(404, "Career not found.")
    ps = [p for p in CAREER_MAP[cid]["projects"] if not level or p["level"].lower() == level.lower()]
    return dict(career=CAREER_MAP[cid]["title"], projects=ps, github_tip="Create one repository per project with a README, screenshots and a short demo video.", source="curated templates")

@app.get("/api/resume")
def resume(u: User = Depends(current_user)):
    p = u.j("profile"); checks = [
        ("Name and contact email", bool(u.name and u.email)), ("Education listed", bool(p.get("education"))),
        ("At least 3 skills", len(u.j("skills")) >= 3), ("At least 1 project", len(p.get("projects", [])) >= 1),
        ("At least 1 achievement", len(p.get("achievements", [])) >= 1), ("Career objective written", bool(u.goals)), ("GitHub link added", bool(p.get("github")))]
    score = round(100 * sum(c for _, c in checks) / len(checks))
    return dict(name=u.name, email=u.email, goals=u.goals, skills={k: v for k, v in u.j("skills").items() if v > 0}, profile=p, score=score,
                checks=[dict(label=l, ok=c) for l, c in checks], note="Only information you entered is shown. Nothing is auto-generated or invented.",
                internship_checklist=["Resume ready", "2+ projects on GitHub", "LinkedIn profile", "Practice 10 interview questions", "Shortlist 10 internships"])

class IQ(BaseModel): career: str = ""; kind: str = "technical"
class IA(BaseModel): question: str; answer: str = Field(min_length=1, max_length=4000)
@app.post("/api/interview/questions")
def iq(b: IQ, u: User = Depends(current_user)): return dict(questions=AI.interview_questions(b.career or u.career_target, b.kind))
@app.post("/api/interview/evaluate")
def ia(b: IA, u: User = Depends(current_user), db: Session = Depends(get_db)):
    r = AI.evaluate_answer(b.answer)
    if AI.llm_available():
        try: r["ai_feedback"] = AI.call_llm("You are a kind interview coach. Give 3 short bullet points and a better sample answer.", f"Question: {b.question}\nAnswer: {b.answer}", 500); r["source"] = "algorithm + llm"
        except Exception: pass
    db.add(Attempt(user_id=u.id, kind="interview", topic=b.question[:90], score=r["score"], total=100)); db.commit()
    return r

@app.get("/api/exams/quiz")
def get_quiz(topic: str, u: User = Depends(current_user)):
    q = AI.quiz(topic)
    if not q: raise HTTPException(404, "Practice banks available: Python, Java, C++, Mathematics, Machine Learning.")
    return dict(topic=topic, questions=q, source="demo question bank")
class QuizSubmit(BaseModel): topic: str; score: int; total: int
@app.post("/api/exams/submit")
def submit_quiz(b: QuizSubmit, u: User = Depends(current_user), db: Session = Depends(get_db)):
    db.add(Attempt(user_id=u.id, kind="quiz", topic=b.topic, score=b.score, total=max(1, b.total))); u.xp += b.score * 10; db.commit(); return dict(ok=True)
@app.get("/api/exams/analytics")
def exam_analytics(u: User = Depends(current_user), db: Session = Depends(get_db)):
    at = db.query(Attempt).filter(Attempt.user_id == u.id, Attempt.kind == "quiz").all(); by = {}
    for a in at: by.setdefault(a.topic, []).append(100 * a.score / a.total)
    topics = [dict(topic=k, avg=round(sum(v) / len(v)), attempts=len(v)) for k, v in by.items()]
    sub = u.j("subjects"); weak = [k for k, v in sub.items() if v < 60] + [t["topic"] for t in topics if t["avg"] < 60]
    ready = round(sum(t["avg"] for t in topics) / len(topics)) if topics else 0
    return dict(topics=topics, weak=sorted(set(weak)), readiness=ready, revision=[dict(topic=w, in_days=d) for w, d in zip(sorted(set(weak)), (1, 3, 7, 14))])

@app.get("/api/resources")
def resources(career: str = "", u: User = Depends(current_user)):
    cid = career or u.career_target or "software-developer"; c = CAREER_MAP.get(cid)
    if not c: raise HTTPException(404, "Career not found.")
    seen, out = set(), []
    for s in c["skills"]:
        for n, url in RES.get(s, []):
            if url not in seen: seen.add(url); out.append(dict(skill=s, name=n, url=url))
    return dict(career=c["title"], resources=out, opportunities=[dict(name=n, url=url, type=t) for n, url, t in OPPORTUNITIES],
                note="Links point to well-known sites. Check each site for current courses and deadlines.")

@app.get("/api/radar")
def radar(u: User = Depends(current_user)): return RADAR

# ---------- teacher / parent / admin ----------
def kid_summary(s, db):
    st = student_stats(s, db); sub = s.j("subjects")
    return dict(id=s.id, name=s.name, class_name=s.class_name, level=s.level, xp=s.xp, streak=st["streak"], consistency=st["consistency"], productivity=st["productivity"],
                avg=round(sum(sub.values()) / len(sub)) if sub else 0, weak=[k for k, v in sub.items() if v < 60], career=s.career_target, subjects=sub, future_ready=st["future_ready"]["overall"], tasks_done=st["tasks_done"])

@app.get("/api/teacher/overview")
def teacher(u: User = Depends(require("teacher", "admin")), db: Session = Depends(get_db)):
    studs = db.query(User).filter(User.role == "student", User.active == True).all(); rows = [kid_summary(s, db) for s in studs]
    gaps = {}
    for r in rows:
        for w in r["weak"]: gaps[w] = gaps.get(w, 0) + 1
    return dict(students=rows, class_avg=round(sum(r["avg"] for r in rows) / len(rows)) if rows else 0, learning_gaps=[dict(subject=k, students=v) for k, v in sorted(gaps.items(), key=lambda x: -x[1])],
                privacy="Teachers see learning data only, never passwords or private notes.")
class Assign(BaseModel): title: str = Field(min_length=1); subject: str = ""; date: str; minutes: int = 30; student_ids: List[int]
@app.post("/api/teacher/assign")
def assign(b: Assign, u: User = Depends(require("teacher", "admin")), db: Session = Depends(get_db)):
    n = 0
    for sid in b.student_ids:
        s = db.get(User, sid)
        if s and s.role == "student": db.add(Task(user_id=sid, title=b.title, subject=b.subject, date=b.date, minutes=b.minutes, priority=1, kind="assignment", assigned_by=u.id)); n += 1
    db.commit(); return dict(assigned=n)

@app.get("/api/parent/overview")
def parent(u: User = Depends(require("parent")), db: Session = Depends(get_db)):
    s = db.query(User).filter(User.email == u.child_email.lower(), User.role == "student").first()
    if not s: raise HTTPException(404, "No linked student. Add your child's registered email in Settings.")
    k = kid_summary(s, db); st = student_stats(s, db)
    tips = ["Celebrate effort and consistency, not only marks.", "Ask your child to explain one thing they learned today."] + [f"Offer a calm, regular slot for {w}." for w in k["weak"]]
    return dict(child=k, week=st["week"], tips=tips, career_progress=dict(target=s.career_target, interests=s.j("interests")), badges=st["badges"])

@app.get("/api/admin/stats")
def admin_stats(u: User = Depends(require("admin")), db: Session = Depends(get_db)):
    by_role = dict(db.query(User.role, func.count(User.id)).group_by(User.role).all())
    recent = datetime.utcnow() - timedelta(days=7)
    active = db.query(User).filter(User.last_login >= recent).count()
    done = db.query(Task).filter(Task.done == True).count(); total = db.query(Task).count()
    careers = {}
    for s in db.query(User).filter(User.role == "student").all():
        if s.career_target: careers[s.career_target] = careers.get(s.career_target, 0) + 1
    return dict(roles=by_role, students=by_role.get("student", 0), active_7d=active, task_completion=round(100 * done / total) if total else 0, tasks_done=done,
                assessments=db.query(User).filter(User.interests != "[]", User.role == "student").count(), quiz_attempts=db.query(Attempt).filter(Attempt.kind == "quiz").count(),
                career_choices=[dict(career=CAREER_MAP[k]["title"], count=v) for k, v in careers.items() if k in CAREER_MAP],
                sample_growth=dict(note="SAMPLE DATA for demonstration", months=["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], users=[40, 85, 150, 240, 360, 480]))
@app.get("/api/admin/users")
def admin_users(u: User = Depends(require("admin")), db: Session = Depends(get_db)):
    return [dict(id=x.id, name=x.name, email=x.email, role=x.role, active=x.active) for x in db.query(User).order_by(User.id).all()]
class RoleIn(BaseModel): role: Optional[str] = None; active: Optional[bool] = None
@app.put("/api/admin/users/{uid}")
def admin_update(uid: int, b: RoleIn, u: User = Depends(require("admin")), db: Session = Depends(get_db)):
    x = db.get(User, uid)
    if not x: raise HTTPException(404, "User not found.")
    if x.id == u.id: raise HTTPException(400, "You cannot change your own role or status.")
    if b.role:
        if b.role not in ("student", "teacher", "parent", "admin"): raise HTTPException(400, "Invalid role.")
        x.role = b.role
    if b.active is not None: x.active = b.active
    db.commit(); return dict(ok=True)

@app.get("/api/health")
def health(): return dict(ok=True)
