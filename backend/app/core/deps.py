from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, hash_api_key
from app.models.user import APIKey, AuditLog, User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> User:
    user: Optional[User] = None

    if credentials and credentials.credentials:
        user_id = decode_access_token(credentials.credentials)
        if user_id:
            user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()

    if user is None and x_api_key:
        key_hash = hash_api_key(x_api_key.strip())
        api_key = (
            db.query(APIKey)
            .filter(APIKey.key_hash == key_hash, APIKey.is_active.is_(True))
            .first()
        )
        if api_key:
            api_key.last_used_at = datetime.now(timezone.utc)
            db.commit()
            user = db.query(User).filter(User.id == api_key.user_id, User.is_active.is_(True)).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authentication credentials.",
        )
    return user


def record_audit(
    db: Session,
    user_id: Optional[str],
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: Optional[dict] = None,
    ip_address: str = "",
) -> None:
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details or {},
        ip_address=ip_address,
    )
    db.add(log)
    db.commit()
