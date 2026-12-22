from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Resolve and return the authenticated user from a Bearer access JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    try:
        payload = decode_token(credentials.credentials, expected_type="access")
        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise _unauthorized("Invalid authentication token")
        user_id = UUID(subject)
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise _unauthorized("Invalid or expired authentication token") from exc

    user = await db.get(User, user_id)
    if user is None:
        raise _unauthorized("User account no longer exists")
    return user
