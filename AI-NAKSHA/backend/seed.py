import json, zlib
from datetime import date, datetime, timedelta
from .database import SessionLocal, Base, engine
from .models import User, Task, Attempt
from .auth import hash_password
from ai_engine.engine import generate_plan

PW = "Demo@123"
DEMOS = [
 dict(name="Priya Sharma", email="student.a@naksha.demo", role="student", level="Class 10", class_name="10-A", career_target="software-developer", lang="en",
      goals="Prepare for MPC and explore technology careers", interests=["math", "science", "tech"], skills={"Mathematics": 3, "Problem Solving": 3, "Python": 1, "Communication": 3},
      subjects={"Mathematics": 82, "Science": 76, "English": 68, "Computer Science": 88, "Social": 55}, xp=320, lb=True),
 dict(name="Arjun Reddy", email="student.b@naksha.demo", role="student", level="Intermediate (MPC)", class_name="Inter-1-MPC", career_target="ai-engineer", lang="en",
      goals="Crack JEE/EAMCET and study AI", interests=["ai", "coding", "math", "electronics"], skills={"Python": 3, "C++": 2, "Mathematics": 4, "Algorithms": 2, "Problem Solving": 4, "Git": 1},
      subjects={"Mathematics": 90, "Physics": 72, "Chemistry": 58, "English": 70}, xp=540, lb=True),
 dict(name="Sneha Rao", email="student.c@naksha.demo", role="student", level="B.Tech 1st year (CSE AI&ML)", class_name="CSE-AIML-1", career_target="ml-engineer", lang="en",
      goals="Machine learning internship and cybersecurity skills", interests=["ai", "coding", "security", "tech"], skills={"Python": 4, "Java": 2, "C++": 1, "Machine Learning": 2, "Cybersecurity": 2, "Software Engineering": 2, "Git": 3, "SQL": 2, "Statistics": 2, "Mathematics": 3},
      subjects={"Programming": 88, "Mathematics": 74, "Data Structures": 60, "Electronics": 52}, xp=760, lb=False),
 dict(name="Mrs. Lakshmi Devi", email="teacher@naksha.demo", role="teacher", level="", class_name="10-A, Inter-1-MPC"),
 dict(name="Mr. Sharma", email="parent@naksha.demo", role="parent", child_email="student.a@naksha.demo"),
 dict(name="Admin User", email="admin@naksha.demo", role="admin"),
]

def seed():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    if db.query(User).count(): db.close(); return False
    today = date.today()
    for d in DEMOS:
        u = User(name=d["name"], email=d["email"], pw_hash=hash_password(PW), role=d["role"], level=d.get("level", ""), class_name=d.get("class_name", ""),
                 career_target=d.get("career_target", ""), lang=d.get("lang", "en"), goals=d.get("goals", ""), child_email=d.get("child_email", ""),
                 interests=json.dumps(d.get("interests", [])), skills=json.dumps(d.get("skills", {})), subjects=json.dumps(d.get("subjects", {})),
                 xp=d.get("xp", 0), show_leaderboard=d.get("lb", False),
                 profile=json.dumps({"education": d.get("level", ""), "projects": [], "achievements": []}))
        db.add(u); db.flush()
        if d["role"] == "student":
            for t in generate_plan(d["subjects"], today - timedelta(days=3), 10, 120):
                done = t["date"] < today.isoformat() and zlib.crc32(t["title"].encode()) % 4 != 0
                db.add(Task(user_id=u.id, done=done, done_at=datetime.utcnow() if done else None, **t))
            db.add(Attempt(user_id=u.id, kind="quiz", topic="Mathematics", score=3, total=4))
    db.commit(); db.close(); return True

if __name__ == "__main__":
    print("Database seeded." if seed() else "Database already has data.")
