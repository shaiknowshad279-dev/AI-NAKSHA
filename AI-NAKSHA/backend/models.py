import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    pw_hash = Column(String(300), nullable=False)
    role = Column(String(20), default="student")
    lang = Column(String(5), default="en")
    level = Column(String(60), default="")          # e.g. "Class 10"
    class_name = Column(String(60), default="")
    goals = Column(Text, default="")
    career_target = Column(String(60), default="")
    child_email = Column(String(150), default="")   # for parents
    interests = Column(Text, default="[]")
    skills = Column(Text, default="{}")
    subjects = Column(Text, default="{}")
    profile = Column(Text, default="{}")            # resume extras: projects, achievements, education
    xp = Column(Integer, default=0)
    show_leaderboard = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    reset_token = Column(String(80), default="")
    reset_exp = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    def j(self, field):
        try: return json.loads(getattr(self, field) or "null") or ({} if field != "interests" else [])
        except Exception: return {} if field != "interests" else []

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String(200)); subject = Column(String(60), default="")
    date = Column(String(10), index=True); minutes = Column(Integer, default=30)
    priority = Column(Integer, default=2); kind = Column(String(20), default="study")
    done = Column(Boolean, default=False); done_at = Column(DateTime, nullable=True)
    assigned_by = Column(Integer, nullable=True)

class Attempt(Base):
    __tablename__ = "attempts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    kind = Column(String(20)); topic = Column(String(100))
    score = Column(Integer, default=0); total = Column(Integer, default=100)
    created_at = Column(DateTime, default=datetime.utcnow)

def task_dict(t):
    return dict(id=t.id, title=t.title, subject=t.subject, date=t.date, minutes=t.minutes, priority=t.priority, kind=t.kind, done=t.done, assigned=t.assigned_by is not None)
