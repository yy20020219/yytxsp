import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional
import jwt
from config import SECRET_KEY

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return f"{salt}:{password_hash.hex()}"

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, password_hash = stored_hash.split(':')
        test_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        return secrets.compare_digest(password_hash, test_hash.hex())
    except (ValueError, AttributeError):
        return False

def generate_token(user_id: int, role: str = 'user') -> str:
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(days=7),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def format_duration(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}秒"
    elif seconds < 3600:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes}分{remaining_seconds}秒"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}小时{minutes}分"

def format_play_count(count: int) -> str:
    if count >= 100000000:
        return f"{count / 100000000:.1f}亿"
    elif count >= 10000:
        return f"{count / 10000:.1f}万"
    else:
        return str(count)

def format_date(date: datetime) -> str:
    if date is None:
        return ""
    return date.strftime("%Y-%m-%d %H:%M")

def generate_star_rating(rating: float, max_stars: int = 5) -> str:
    full_stars = int(rating)
    has_half_star = (rating - full_stars) >= 0.5
    empty_stars = max_stars - full_stars - (1 if has_half_star else 0)
    
    stars = "★" * full_stars
    if has_half_star:
        stars += "☆"
    stars += "☆" * empty_stars
    
    return stars

def truncate_text(text: str, max_length: int) -> str:
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def validate_email(email: str) -> bool:
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username: str) -> bool:
    if not username:
        return False
    if len(username) < 3 or len(username) > 50:
        return False
    import re
    pattern = r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$'
    return re.match(pattern, username) is not None

def validate_password(password: str) -> tuple:
    if len(password) < 6:
        return False, "密码长度至少为6个字符"
    if len(password) > 128:
        return False, "密码长度不能超过128个字符"
    return True, "密码有效"
