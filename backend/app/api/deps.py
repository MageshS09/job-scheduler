import uuid

import jwt
from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidCredentialsError
from app.core.security import decode_access_token
from app.db.session import get_db
from shared.models import User


async def get_current_user(
    authorization: str = Header(default=""),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization.lower().startswith("bearer "):
        raise InvalidCredentialsError("Missing or malformed Authorization header")

    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError:
        raise InvalidCredentialsError("Invalid or expired access token")

    user = await db.get(User, uuid.UUID(payload["sub"]))
    if user is None:
        raise InvalidCredentialsError("User no longer exists")

    return user
