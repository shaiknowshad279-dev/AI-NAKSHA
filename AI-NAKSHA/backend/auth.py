import hashlib, hmac, os, secrets
from datetime import datetime, timedelta
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .config import SECRET, TOKEN_HOURS
from .database import get_db
from .models import User

def hash_password(pw):
    salt = os.urandom(16); dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000)
    return "pbkdf2$" + salt.hex() + "$" + dk.hex()

def verify_password(pw, stored):
    try:
        _, salt, dk = stored.split("$")
        return hmac.compare_digest(hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex(), dk)
    except Exception: return False

def make_token(user):
    return jwt.encode({"sub": str(user.id), "role": user.role, "exp": datetime.utcnow() + timedelta(hours=TOKEN_HOURS)}, SECRET, algorithm="HS256")

bearer = HTTPBearer(auto_error=False)
def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    if not cred: raise HTTPException(401, "Please log in.")
    try: data = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except Exception: raise HTTPException(401, "Session expired. Please log in again.")
    u = db.get(User, int(data["sub"]))
    if not u or not u.active: raise HTTPException(401, "Account not available.")
    return u

def require(*roles):
    def dep(u: User = Depends(current_user)):
        if u.role not in roles: raise HTTPException(403, "You do not have access to this area.")
        return u
    return dep

def new_reset_token(): return secrets.token_urlsafe(24)
