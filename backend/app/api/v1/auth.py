import uuid
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, record_audit
from app.core.security import create_access_token, generate_api_key, hash_password, verify_password
from app.engines.profile_manager import ensure_default_profile
from app.engines.starter_catalog import seed_starter_references
from app.models.user import APIKey, User, UserSettings
from app.schemas.auth import (
    APIKeyCreateRequest,
    APIKeyResponse,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
    UserSettingsUpdate,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, request: Request, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.username == payload.username)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or username already registered.")

    user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    db.flush()

    settings = UserSettings(user_id=user.id)
    db.add(settings)
    db.commit()
    db.refresh(user)

    ensure_default_profile(db, user.id)
    seed_starter_references(db, user.id)
    record_audit(db, user.id, "user.register", "user", user.id, ip_address=request.client.host if request.client else "")

    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user_id=user.id, email=user.email, username=user.username)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user_id=user.id, email=user.email, username=user.username)


@router.post("/demo-guest", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def create_guest_sandbox(request: Request, db: Session = Depends(get_db)):
    """Provision an isolated guest sandbox workspace with curated starter references for instant evaluation."""
    suffix = uuid.uuid4().hex[:8]
    user = User(
        email=f"guest-{suffix}@sandbox.persona-ui.local",
        username=f"guest_{suffix}",
        hashed_password=hash_password(uuid.uuid4().hex),
        full_name="Guest Sandbox",
    )
    db.add(user)
    db.flush()
    db.add(UserSettings(user_id=user.id))
    db.commit()
    db.refresh(user)

    ensure_default_profile(db, user.id)
    seed_starter_references(db, user.id)
    record_audit(db, user.id, "user.demo_guest", "user", user.id, ip_address=request.client.host if request.client else "")
    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user_id=user.id, email=user.email, username=user.username)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/settings")
def get_settings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    return {
        "behavioral_learning_consent": settings.behavioral_learning_consent if settings else True,
        "allow_profile_sharing": settings.allow_profile_sharing if settings else False,
        "default_framework": settings.default_framework if settings else "nextjs",
        "ai_provider_preference": settings.ai_provider_preference if settings else "ollama",
    }


@router.patch("/settings")
def update_settings(
    payload: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not settings:
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(settings, field, value)
    db.commit()
    db.refresh(settings)
    return {
        "behavioral_learning_consent": settings.behavioral_learning_consent,
        "allow_profile_sharing": settings.allow_profile_sharing,
        "default_framework": settings.default_framework,
        "ai_provider_preference": settings.ai_provider_preference,
    }


@router.post("/api-keys", response_model=APIKeyResponse, status_code=status.HTTP_201_CREATED)
def create_api_key(
    payload: APIKeyCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    raw, prefix, key_hash = generate_api_key()
    key = APIKey(
        user_id=current_user.id,
        name=payload.name,
        key_prefix=prefix,
        key_hash=key_hash,
        scopes=payload.scopes,
    )
    db.add(key)
    db.commit()
    db.refresh(key)
    record_audit(db, current_user.id, "api_key.create", "api_key", key.id)
    return APIKeyResponse(
        id=key.id,
        name=key.name,
        key_prefix=key.key_prefix,
        scopes=key.scopes,
        is_active=key.is_active,
        created_at=key.created_at,
        raw_key=raw,
    )


@router.get("/api-keys", response_model=list[APIKeyResponse])
def list_api_keys(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(APIKey).filter(APIKey.user_id == current_user.id).all()


@router.delete("/account", status_code=status.HTTP_200_OK)
def delete_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_id = current_user.id
    db.delete(current_user)
    db.commit()
    return {"deleted": True, "user_id": user_id}
