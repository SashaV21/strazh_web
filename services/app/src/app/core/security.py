import asyncio
import datetime
import hashlib
import secrets
import uuid

import bcrypt
import jwt

from app.core.config import get_settings
from app.core.exceptions import InvalidTokenError


async def hash_password_async(plain_password: str) -> str:
    return await asyncio.to_thread(hash_password, plain_password)


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()


async def verify_password_async(
    plain_password: str, hashed_password: str
) -> bool:
    return await asyncio.to_thread(
        verify_password, plain_password, hashed_password
    )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def create_access_token(user_id: uuid.UUID) -> str:
    expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        minutes=get_settings().auth.access_token_expire
    )
    payload = {"sub": str(user_id), "exp": expire, "jti": uuid.uuid4().hex}
    return jwt.encode(
        payload,
        get_settings().auth.jwt_secret_str,
        algorithm=get_settings().auth.jwt_algorithm,
    )


def decode_access_token(token: str) -> uuid.UUID:
    try:
        payload = jwt.decode(
            token,
            get_settings().auth.jwt_secret_str,
            algorithms=[get_settings().auth.jwt_algorithm],
        )
    except jwt.PyJWTError as e:
        raise InvalidTokenError("Invalid or expired token") from e

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidTokenError("Token missing subject")

    return uuid.UUID(user_id)


def create_refresh_token() -> str:
    return secrets.token_hex(32)


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()
