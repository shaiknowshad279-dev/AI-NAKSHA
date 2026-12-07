"""Run with SET_API_KEY.bat. Saves your Anthropic API key into the .env file."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
env = ROOT / ".env"
if not env.exists():
    ex = ROOT / ".env.example"
    env.write_text(ex.read_text(encoding="utf-8-sig") if ex.exists() else "", encoding="utf-8")
print("Get a key from https://console.anthropic.com/ (API keys). Keep it private.")
key = input("Paste your API key here and press Enter (or just Enter to cancel): ").strip().strip('"').strip("'")
if not key:
    print("No key entered. Nothing changed."); sys.exit(0)
if not key.startswith("sk-ant"):
    if input("This does not look like an Anthropic key (they start with sk-ant). Save anyway? (y/n): ").strip().lower() != "y":
        print("Cancelled."); sys.exit(0)
lines, done = [], False
for ln in env.read_text(encoding="utf-8-sig").splitlines():
    if ln.strip().startswith("ANTHROPIC_API_KEY="): lines.append("ANTHROPIC_API_KEY=" + key); done = True
    else: lines.append(ln)
if not done: lines.append("ANTHROPIC_API_KEY=" + key)
env.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Saved. Now close the AI NAKSHA windows, run START.bat, then run CHECK_COPILOT.bat to confirm.")
