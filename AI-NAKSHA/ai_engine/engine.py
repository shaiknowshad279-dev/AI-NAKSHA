"""Deterministic, explainable engine + optional LLM. Every result says its source: 'algorithm', 'llm' or 'demo'."""
import os, json, random
from datetime import date, timedelta
from .careers import *
from . import knowledge as KB

INTEREST_TAGS = ["math", "science", "tech", "coding", "ai", "design", "art", "business", "biology", "security",
                 "research", "electronics", "communication", "cloud", "games"]
SUBJECT_ALIAS = {"Computer Science": ["Computer Science", "Computers", "Programming"], "Mathematics": ["Mathematics", "Maths"]}

def _subject_score(subjects, names):
    vals = []
    for n in names:
        for k, v in subjects.items():
            if k.lower() in [a.lower() for a in SUBJECT_ALIAS.get(n, [n])]:
                vals.append(v)
    return (sum(vals) / len(vals) / 100) if vals else None

def recommend(interests, skills, subjects, top=6):
    out = []
    for c in CAREERS:
        ci = set(c["interests"]); ui = set(interests)
        interest = len(ci & ui) / len(ci)
        req = c["skills"]; have = {k: v for k, v in skills.items()}
        skill = sum(min(have.get(s, 0), r) for s, r in req.items()) / sum(req.values())
        apt = _subject_score(subjects, c["subjects"])
        apt_v = apt if apt is not None else 0.5
        score = round(100 * (0.40 * interest + 0.35 * skill + 0.25 * apt_v))
        reasons = []
        if ci & ui: reasons.append("Matches your interests: " + ", ".join(sorted(ci & ui)))
        strong = [s for s, r in req.items() if have.get(s, 0) >= r]
        if strong: reasons.append("You already meet the level for: " + ", ".join(strong))
        if apt is not None and apt >= 0.7: reasons.append("Strong marks in related subjects")
        if not reasons: reasons.append("Low match today. Building the listed skills would raise it.")
        out.append(dict(id=c["id"], title=c["title"], summary=c["summary"], score=score, reasons=reasons,
                        trend=c["trend"], breakdown=dict(interest=round(interest * 100), skills=round(skill * 100), aptitude=round(apt_v * 100))))
    out.sort(key=lambda x: -x["score"])
    return out[:top] if top else out

def skill_gap(skills, career_id):
    c = CAREER_MAP[career_id]; rows = []
    for s, req in c["skills"].items():
        have = skills.get(s, 0); gap = max(0, req - have)
        rows.append(dict(skill=s, have=have, required=req, gap=gap,
                         priority="High" if gap >= 3 else "Medium" if gap == 2 else "Low" if gap == 1 else "Done",
                         weeks=gap * 3, resources=[dict(name=n, url=u) for n, u in RES.get(s, [])]))
    rows.sort(key=lambda r: -r["gap"])
    return dict(career=c["title"], rows=rows, total_weeks=sum(r["weeks"] for r in rows),
                projects=c["projects"], note="Duration is a rough estimate at ~5 hours/week per level of gap.")

def future_ready(skills):
    def avg(group):
        vals = [skills.get(s, 0) for s in group]
        return round(sum(vals) / (len(vals) * 5) * 100)
    t, a, c, h = avg(TECH), avg(ANALYTICAL), avg(CREATIVE), avg(HUMAN)
    return dict(technical=t, analytical=a, creative=c, human=h, overall=round((t + a + c + h) / 4))

def generate_plan(subjects, start, days=7, daily_minutes=120, exam_date=None):
    """Weaker subjects get more time. Sunday is a lighter day. Returns task dicts."""
    if not subjects: subjects = {"Mathematics": 60, "Science": 60, "English": 60}
    weights = {s: max(0.5, (100 - v) / 50 + 0.5) for s, v in subjects.items()}
    total = sum(weights.values()); tasks = []
    for d in range(days):
        day = start + timedelta(days=d)
        minutes = daily_minutes // 2 if day.weekday() == 6 else daily_minutes
        near_exam = exam_date and 0 <= (exam_date - day).days <= 3
        ordered = sorted(weights, key=lambda s: -weights[s])
        chosen = ordered[:3 if minutes > 60 else 2]; ctotal = sum(weights[x] for x in chosen)
        for i, s in enumerate(chosen):
            share = max(25, round(minutes * weights[s] / ctotal / 5) * 5)
            kind = "revision" if near_exam or (i == 2 and d % 3 == 2) else "study"
            tasks.append(dict(title=("Revise " if kind == "revision" else "Study ") + s + (" - chapter " + str(d + 1) if kind == "study" else " - key formulas and notes"),
                              subject=s, date=day.isoformat(), minutes=min(share, 90), priority=1 if weights[s] == max(weights.values()) else 2, kind=kind))
    return tasks

def productivity(tasks, today):
    t = [x for x in tasks if x["date"] == today.isoformat()]
    return round(100 * sum(1 for x in t if x["done"]) / len(t)) if t else 0

def streak(tasks, today):
    done_days = {x["date"] for x in tasks if x["done"]}
    n, d = 0, today
    if d.isoformat() not in done_days: d -= timedelta(days=1)
    while d.isoformat() in done_days: n += 1; d -= timedelta(days=1)
    return n

def risk_alerts(subjects, tasks, today):
    alerts = []
    for s, v in subjects.items():
        if v < 50: alerts.append(f"{s} could use extra practice. A short daily session will help build confidence.")
    missed = [t for t in tasks if t["date"] < today.isoformat() and not t["done"]]
    if len(missed) >= 3: alerts.append(f"{len(missed)} tasks are waiting from earlier days. Use Study Recovery to reschedule them gently.")
    return alerts or ["You are on track. Keep going!"]

def badges(xp, st, done_count):
    b = []
    if done_count >= 1: b.append("First Step")
    if done_count >= 10: b.append("Ten Tasks Done")
    if st >= 3: b.append("3-Day Streak")
    if st >= 7: b.append("Weekly Streak")
    if xp >= 500: b.append("XP 500")
    return b

# ---------- Interview, quiz, copilot ----------
GENERIC_Q = ["Tell me about yourself and why you chose this field.", "Describe a project you are proud of. What was your role?",
             "Tell me about a time you faced a difficulty and how you solved it.", "Where do you see yourself in five years?"]
TECH_Q = {"ai-engineer": ["What is overfitting and how do you reduce it?", "Explain the difference between supervised and unsupervised learning."],
          "ml-engineer": ["How would you deploy a trained model as an API?", "What is data leakage?"],
          "data-scientist": ["How do you handle missing values?", "What does a p-value mean?"],
          "cybersecurity-analyst": ["What is the difference between symmetric and asymmetric encryption?", "How does phishing work and how can it be prevented?"],
          "software-developer": ["What is the difference between a list and a dictionary in Python?", "Explain REST APIs in simple words."],
          "java-developer": ["What is the difference between an interface and an abstract class?", "Explain how garbage collection works in Java.", "What is the difference between == and equals() in Java?"],
          "cpp-developer": ["What is the difference between a pointer and a reference in C++?", "Explain RAII and why smart pointers are useful.", "What is the difference between stack and heap memory?"],
          "game-developer": ["What is a game loop and why is it needed?", "How would you detect a collision between two rectangles?"]}

def interview_questions(career_id, kind):
    if kind == "hr": return GENERIC_Q
    return TECH_Q.get(career_id, ["Explain a core concept of this field in simple words.", "How would you approach learning a new tool quickly?"]) 

def evaluate_answer(answer):
    words = answer.split(); n = len(words); low = answer.lower()
    if n == 0:
        return dict(score=0, clarity=0, structure=0, completeness=0, feedback=["Please write an answer first."],
                    improved="Suggested structure: Situation, Task, Action, Result.", source="algorithm (rule-based rubric)")
    clarity = min(100, 40 + n * 2) if n < 30 else 90 if n <= 150 else 75
    structure = 40 + 15 * sum(1 for k in ["because", "for example", "result", "first", "then", "learned"] if k in low)
    completeness = min(100, n * 2.5)
    score = round(min(100, (clarity + min(structure, 100) + completeness) / 3))
    tips = []
    if n < 30: tips.append("Add more detail. Aim for 60-120 words.")
    if "for example" not in low and "example" not in low: tips.append("Include a concrete example.")
    if not any(k in low for k in ["result", "learned", "outcome"]): tips.append("End with the result or what you learned (STAR method).")
    return dict(score=score, clarity=round(clarity), structure=min(100, structure), completeness=round(completeness),
                feedback=tips or ["Clear and well structured. Add one measurable result to make it stronger."],
                improved="Suggested structure: Situation, Task, Action, Result. Start with context in one sentence, explain what YOU did, then state the result.",
                source="algorithm (rule-based rubric)")

QUIZ = {
 "python": [("Which keyword defines a function in Python?", ["def", "func", "function", "lambda"], 0, "Functions start with def."),
            ("What does len([1,2,3]) return?", ["2", "3", "4", "Error"], 1, "It counts items."),
            ("Which is immutable?", ["list", "dict", "tuple", "set"], 2, "Tuples cannot be changed."),
            ("What is the output of 2 ** 3?", ["6", "8", "9", "5"], 1, "** is exponent.")],
 "mathematics": [("What is the derivative of x^2?", ["x", "2x", "x^2", "2"], 1, "Power rule: bring the power down."),
                 ("Value of sin(90°)?", ["0", "1", "0.5", "-1"], 1, "sin 90° = 1."),
                 ("Sum of angles in a triangle?", ["90°", "180°", "270°", "360°"], 1, "Always 180°."),
                 ("Solve: 2x + 6 = 14", ["x=2", "x=4", "x=10", "x=8"], 1, "2x = 8, so x = 4.")],
 "java": [("Which keyword creates an object in Java?", ["make", "new", "create", "object"], 1, "new allocates a new object."),
          ("Which method is the entry point of a Java program?", ["start()", "run()", "main()", "init()"], 2, "public static void main(String[] args)."),
          ("Which is NOT a primitive type?", ["int", "boolean", "String", "double"], 2, "String is a class, not a primitive."),
          ("Which concept lets a class reuse another class's code?", ["Encapsulation", "Inheritance", "Compilation", "Overloading"], 1, "A subclass extends a parent class."),
          ("Which keyword makes a class inherit from another?", ["implements", "extends", "inherits", "super"], 1, "Classes use extends; interfaces use implements.")],
 "c++": [("Which operator gives the address of a variable?", ["*", "&", "->", "::"], 1, "& takes an address; * dereferences a pointer."),
         ("What does cout do?", ["Reads input", "Prints output", "Allocates memory", "Ends the program"], 1, "cout sends output to the screen."),
         ("Which STL container is a resizable array?", ["array[]", "vector", "pair", "tuple"], 1, "std::vector grows with push_back."),
         ("Which keyword releases memory created with new?", ["free", "delete", "remove", "release"], 1, "Use delete (delete[] for arrays)."),
         ("The null pointer literal in modern C++ is...", ["0x1", "NULL string", "nullptr", "void"], 2, "nullptr is the type-safe null pointer.")],
 "machine learning": [("Which is a supervised task?", ["Clustering", "Classification", "Dimensionality reduction", "Anomaly search"], 1, "Classification uses labels."),
                      ("Overfitting means the model...", ["is too simple", "memorises training data", "has no data", "is always accurate"], 1, "It fits noise."),
                      ("A common train/test split is...", ["50/50 only", "80/20", "100/0", "10/90"], 1, "80/20 is a common default."),
                      ("Accuracy is...", ["correct predictions / total", "errors / total", "precision only", "recall only"], 0, "Correct over total.")],
}

def quiz(topic):
    key = topic.lower().strip()
    key = {"cpp": "c++", "c plus plus": "c++", "c/c++": "c++"}.get(key, key)
    if not key: return None
    bank = QUIZ.get(key) or next((v for k, v in QUIZ.items() if k in key or key in k), None)
    if not bank: return None
    return [dict(q=q, options=o, answer=a, explanation=e) for q, o, a, e in bank]

LANG = {"en": "English", "hi": "Hindi", "te": "Telugu"}
DEFAULT_MODELS = ["claude-sonnet-5-5", "claude-sonnet-4-6"]

def llm_available():
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    # empty values and placeholders such as "your-key-here" do not count as a key
    return len(key) > 20 and "your" not in key.lower()

def call_llm(system, user, max_tokens=900):
    import httpx
    first = os.getenv("ANTHROPIC_MODEL", "").strip()
    models = ([first] if first else []) + [m for m in DEFAULT_MODELS if m != first]
    r = None
    for model in models:
        r = httpx.post("https://api.anthropic.com/v1/messages", timeout=40,
                       headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"].strip(), "anthropic-version": "2023-06-01", "content-type": "application/json"},
                       json={"model": model, "max_tokens": max_tokens, "system": system, "messages": [{"role": "user", "content": user}]})
        if r.status_code in (400, 404) and "model" in r.text.lower():
            continue  # this model name is not available, try the next one
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json()["content"])
    r.raise_for_status()

def explain_error(e):
    try: import httpx
    except Exception: return f"{type(e).__name__}: {str(e)[:150]}"
    if isinstance(e, httpx.HTTPStatusError):
        c = e.response.status_code
        if c == 401: return "The API key was rejected (401). Run SET_API_KEY.bat and paste a valid key."
        if c == 403: return "This API key is not allowed to do that (403)."
        if c in (400, 404): return f"The request was refused ({c}). Check ANTHROPIC_MODEL in .env."
        if c == 429: return "Rate limit reached (429). Wait a minute and try again."
        if c >= 500: return f"The AI service is having trouble ({c}). Try again later."
    if isinstance(e, (httpx.ConnectError, httpx.TimeoutException)):
        return "Could not reach the AI service. Check your internet connection or firewall."
    return f"{type(e).__name__}: {str(e)[:150]}"

PROMPTS = {"explain": "Explain this concept step by step", "summarize": "Summarize this study material in bullet points",
           "mcq": "Create 5 multiple-choice questions with answers and one-line explanations about", "practice": "Create 5 practice questions with worked answers about",
           "flashcards": "Create 8 flashcards (Q: / A:) about", "notes": "Write concise revision notes about", "hint": "Give a hint, not the full answer, for",
           "code": "Explain this code line by line for a beginner, then summarise what it does", "debug": "Find the bugs in this code, explain each one simply, and show the corrected code"}

def copilot(mode, text, level="simple", lang="en"):
    mode = mode if mode in PROMPTS else "explain"
    text = (text or "").strip()
    if not text: return dict(source="demo", text="Please type a topic or question first.")
    note = ""
    if llm_available():
        try:
            sys_p = (f"You are a friendly tutor for students in India. Use {LANG.get(lang, 'English')} and a {level} level. Be accurate; say if unsure. "
                     "For programming (Java, C++, Python) show short code examples inside fenced code blocks.")
            return dict(source="llm", text=call_llm(sys_p, f"{PROMPTS[mode]}:\n{text}", 1200))
        except Exception as e:
            note = f"(Real AI could not be used: {explain_error(e)} Showing built-in answer instead.)\n\n"
    local = KB.local_answer(mode, text)
    if local:
        if lang != "en": local += "\n\n(Built-in notes are in English. Real AI can answer in Hindi or Telugu once an API key is added.)"
        return dict(source="local", text=note + local)
    t = text[:300]
    demo = {
     "explain": f"**{t}**\n\n1. Start with the big idea in one sentence.\n2. Break it into 2-3 small parts.\n3. Try one simple real-life example.\n4. Check yourself: can you explain it to a friend?",
     "summarize": f"- Main topic: {t[:80]}\n- Identify definitions and highlight them.\n- List 3 key facts.\n- Write 1 question you still have.",
     "mcq": f"Demo MCQ on '{t[:60]}':\nQ1. Which statement best defines the topic?\nA) ... B) ... C) ... D) ...\n(Connect an API key to generate real questions.)",
     "practice": f"Practice on '{t[:60]}':\n1. Define it in your own words.\n2. Give one example.\n3. Solve one numerical/applied problem.",
     "flashcards": f"Q: What is {t[:60]}?\nA: Write the definition here.\nQ: Give one example.\nA: ...",
     "notes": f"Revision notes: {t[:60]}\n- Definition\n- Key formulas/terms\n- Common mistakes\n- One worked example",
     "hint": f"Hint: break '{t[:60]}' into smaller steps. What is given? What is asked? Which rule connects them?",
     "code": "Paste the code you want explained (a few lines of Java, C++ or Python).",
     "debug": "Paste the code that is not working, and say what error you see."}[mode]
    return dict(source="demo", text=note + demo + "\n\n_Demo template: this topic is not in the built-in notes. Run SET_API_KEY.bat for real AI answers on any topic._")
