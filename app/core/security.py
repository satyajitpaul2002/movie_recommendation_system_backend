from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError, ExpiredSignatureError
from fastapi import Header, HTTPException, Depends, Request
from requests_oauthlib import OAuth2Session
from app.core.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, REDIRECT_URI, SCOPE, AUTHORIZATION_BASE_URL, TOKEN_URL
from app.utils.validators import is_strong_password
from functools import wraps
# ----------------------------
# Google OAuth2 Client
# ----------------------------
class OAuth2Client:
    def __init__(self):
        self.google = OAuth2Session(
            client_id=GOOGLE_CLIENT_ID,
            scope=SCOPE,
            redirect_uri=REDIRECT_URI
        )

    def get_authorization_url(self):
        authorization_url, state = self.google.authorization_url(
            AUTHORIZATION_BASE_URL,
            access_type="offline",
            prompt="select_account"
        )
        return authorization_url, state

    def fetch_token(self, code: str):
        token = self.google.fetch_token(
            TOKEN_URL,
            client_secret=GOOGLE_CLIENT_SECRET,
            code=code
        )
        return token

    def get_user_info(self):
        resp = self.google.get("https://www.googleapis.com/oauth2/v3/userinfo")
        return resp.json()


# ----------------------------
# JWT Utilities
# ----------------------------
def create_access_token(user_id: int, username: str, role: str):
    """Generate JWT token"""
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user_id),
        "username": username,
        "role": role,
        "exp": expire
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token, expire


def get_token_from_header(authorization: str | None = Header(None)) -> str:
    """Extract token from Authorization header"""
    if authorization is None:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    parts = authorization.split()
    if len(parts) < 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return parts[1]


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        username = payload.get("username")
        role = payload.get("role")
        exp = payload.get("exp")

        if not user_id or not username or not role:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return {"user_id": user_id, "username": username, "role": role, "exp": exp}

    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except JWTError as e:
        raise HTTPException(status_code=401, detail="Invalid token")

# ----------------------------
# Password Utilities
# ----------------------------
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    if not is_strong_password(password):
        raise ValueError("Password is too weak")
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ----------------------------
# Dependencies// Redundant currently as wrote JWT Middlewares. 
# ----------------------------
def get_current_user(token: str = Depends(get_token_from_header)) -> dict:
    return decode_access_token(token)


# ----------------------------
# Decorators
# ----------------------------
def login_required(func):
    @wraps(func)
    async def wrapper(request: Request, *args, **kwargs):
        user = getattr(request.state, "user", None)
        if not user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        return await func(request, *args, **kwargs)
    return wrapper


def admin_required(func):
    @wraps(func)
    async def wrapper(request: Request, *args, **kwargs):
        user = getattr(request.state, "user", None)
        if not user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        if user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        return await func(request, *args, **kwargs)
    return wrapper