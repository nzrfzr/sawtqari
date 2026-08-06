"""Service autentikasi admin — PBKDF2 + sesi cookie (keputusan O2/D32).

Tanpa dependency tambahan: PBKDF2-SHA256 bawaan `hashlib`, sesi berupa UUID acak
di cookie HttpOnly. Sesi in-memory (dict) mengikuti pola job YouTube (D23) —
skala personal satu proses; logout/restart backend mengakhiri sesi.
"""
import hashlib
import hmac
import secrets

# Parameter hash: format tersimpan
# pbkdf2_sha256$<iterasi>$<salt_hex>$<hash_hex>
_PBKDF2_ITERATIONS = 390_000

COOKIE_NAME = "sawtqari_admin"
# Sesi bertahan 7 hari (personal use — jarang login ulang).
SESSION_MAX_AGE_SECONDS = 7 * 24 * 3600


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${_PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Pembandingkan constant-time; format rusak dianggap gagal, bukan error."""
    try:
        _, iter_str, salt_hex, hash_hex = stored.split("$")
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, AttributeError):
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(digest, expected)


# token -> username; sengaja in-memory (D23) — cukup untuk satu proses personal.
_sessions: dict[str, str] = {}
_MAX_SESSIONS = 50


def create_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    _sessions[token] = username
    # Batasi memori: buang sesi tertua kalau registry membengkak.
    while len(_sessions) > _MAX_SESSIONS:
        oldest = next(iter(_sessions))
        _sessions.pop(oldest, None)
    return token


def session_username(token: str | None) -> str | None:
    if not token:
        return None
    return _sessions.get(token)


def destroy_session(token: str | None) -> None:
    if token:
        _sessions.pop(token, None)
