import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = None
# Reads .env (also accepts _env, in case a download renamed it). Handles Windows Notepad BOM.
for _name in (".env", "_env"):
    _f = ROOT / _name
    if _f.exists():
        ENV_FILE = _f
        for line in _f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line: continue
            k, v = line.split("=", 1)
            k = k.strip(); v = v.strip().strip('"').strip("'")
            if k and not os.environ.get(k): os.environ[k] = v
        break
(ROOT / "database").mkdir(exist_ok=True)
SECRET = os.getenv("SECRET_KEY", "dev-secret-change-me-please-0123456789")
DB_URL = os.getenv("DATABASE_URL") or ("sqlite:///" + str(ROOT / "database" / "naksha.db").replace("\\", "/"))
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS") or "12")
