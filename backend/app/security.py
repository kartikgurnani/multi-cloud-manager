"""Password hashing + JWT + credential-vault helpers."""
import base64, hashlib, hmac, json, os
from datetime import datetime, timedelta, timezone
from cryptography.fernet import Fernet
from jose import jwt
from .config import settings

ALGORITHM = "HS256"

# PBKDF2-HMAC-SHA256 via stdlib — no native deps, no 72-byte bcrypt limit.
_ITERATIONS = 260_000

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return f"pbkdf2${_ITERATIONS}${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"

def verify_password(password: str, hashed: str) -> bool:
    try:
        _, iters, salt_b64, dk_b64 = hashed.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), base64.b64decode(salt_b64), int(iters))
        return hmac.compare_digest(dk, base64.b64decode(dk_b64))
    except Exception:
        return False

def create_access_token(subject: str, tenant_id: str, role: str, expires_minutes: int | None = None) -> str:
    lifetime = settings.access_token_expire_minutes if expires_minutes is None else expires_minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=lifetime)
    payload = {"sub": subject, "tenant_id": tenant_id, "role": role, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])

def _fernet() -> Fernet:
    # Derive a stable 32-byte Fernet key from SECRET_KEY so any strong secret works.
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.secret_key.encode()).digest())
    return Fernet(key)

def encrypt_credentials(creds: dict) -> str:
    return _fernet().encrypt(json.dumps(creds).encode()).decode()

def decrypt_credentials(blob: str) -> dict:
    return json.loads(_fernet().decrypt(blob.encode()).decode())
