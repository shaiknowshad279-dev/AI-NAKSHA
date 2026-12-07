"""Run with CHECK_COPILOT.bat. Tells you exactly why Copilot is (or is not) using real AI. Never prints your key."""
import os
from backend import config
from ai_engine import engine as E

print("=== AI NAKSHA Copilot check ===")
print("Settings file read :", config.ENV_FILE or "NONE FOUND (the file must be named .env and sit next to INSTALL.bat)")
key = os.getenv("ANTHROPIC_API_KEY", "").strip()
print("API key            :", ("set (" + str(len(key)) + " characters, starts with " + key[:6] + "...)") if key else "EMPTY -> Copilot uses the built-in offline tutor")
print("Real AI enabled    :", E.llm_available())
print()
print("--- Built-in tutor test (works without a key) ---")
r = E.copilot("explain", "What are pointers in C++?")
print("source:", r["source"], "|", r["text"].splitlines()[0])
print()
if E.llm_available():
    print("--- Real AI test (calls the internet) ---")
    try:
        out = E.call_llm("You are a tutor.", "Reply with exactly: AI OK", 20)
        print("SUCCESS. Real AI replied:", out.strip()[:80])
    except Exception as e:
        print("FAILED:", E.explain_error(e))
else:
    print("To turn on real AI: double-click SET_API_KEY.bat and paste your key.")
