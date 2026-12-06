from datetime import datetime, timedelta, timezone
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_signed_session_jwt,
    generate_session_token,
    get_current_user,
    hash_password,
    hash_token,
    validate_password_strength,
    verify_password,
)
from app.models.notifications import Notification
from app.models.resume import Resume
from app.models.user import PasswordResetToken, User, UserProfile, UserSession
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    PasswordResetResponse,
    RegisterRequest,
    ResetPasswordRequest,
    UserResponse,
)
from app.services.resume_parser import delete_private_resume_file

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def _issue_session(response: Response, request: Request, user: User, db: Session) -> str:
    raw_sid = generate_session_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.SESSION_EXPIRE_HOURS)
    db_session = UserSession(
        user_id=user.id,
        session_token_hash=hash_token(raw_sid),
        user_agent=(request.headers.get("User-Agent") or "")[:500],
        ip_address=request.client.host if request.client else None,
        expires_at=expires_at,
    )
    db.add(db_session)
    db.commit()

    jwt_token = create_signed_session_jwt(raw_sid, user.id, expires_at)
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=jwt_token,
        httponly=True,
        samesite="lax",
        secure=settings.APP_ENV == "production",
        max_age=settings.SESSION_EXPIRE_HOURS * 3600,
        path="/",
    )
    return jwt_token


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    if db.query(User).filter(User.email == email_norm).first():
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    pwd_err = validate_password_strength(payload.password)
    if pwd_err:
        raise HTTPException(status_code=400, detail=pwd_err)

    user = User(
        email=email_norm,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        onboarding_completed=False,
    )
    db.add(user)
    db.flush()

    profile = UserProfile(
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        technical_skills=[],
        soft_skills=[],
        interests=[],
        preferred_job_roles=[],
        preferred_job_locations=[],
    )
    db.add(profile)
    db.add(
        Notification(
            user_id=user.id,
            title="Welcome to CareerCompass AI",
            message="Complete your onboarding profile and upload your resume to unlock personalized NVIDIA Nemotron career insights.",
            notification_type="system",
            link_url="/onboarding",
        )
    )
    db.commit()
    db.refresh(user)

    token = _issue_session(response, request, user, db)
    return AuthResponse(
        user=UserResponse.model_validate(user),
        session_token=token,
        message="Account created successfully.",
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email_norm, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = _issue_session(response, request, user, db)
    return AuthResponse(
        user=UserResponse.model_validate(user),
        session_token=token,
        message="Logged in successfully.",
    )


@router.post("/logout")
def logout(request: Request, response: Response, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session_id = getattr(request.state, "session_id", None)
    if session_id:
        sess = db.query(UserSession).filter(UserSession.id == session_id).first()
        if sess:
            sess.is_revoked = True
            db.commit()
    response.delete_cookie(key=settings.SESSION_COOKIE_NAME, path="/")
    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.post("/forgot-password", response_model=PasswordResetResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email_norm).first()
    if not user:
        return PasswordResetResponse(
            message="If an account exists for that email, password reset instructions have been generated."
        )

    raw_token = secrets.token_urlsafe(32)
    reset_record = PasswordResetToken(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
    )
    db.add(reset_record)
    db.commit()

    preview = raw_token if settings.APP_ENV == "development" and not settings.is_email_configured else None
    return PasswordResetResponse(
        message="Password reset token generated (valid for 30 minutes).",
        reset_token_preview=preview,
    )


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hash_token(payload.token.strip())
    record = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token_hash == token_hash, PasswordResetToken.used.is_(False))
        .first()
    )
    if not record:
        raise HTTPException(status_code=400, detail="Invalid or already used reset token.")

    now = datetime.now(timezone.utc)
    exp = record.expires_at if record.expires_at.tzinfo else record.expires_at.replace(tzinfo=timezone.utc)
    if exp < now:
        raise HTTPException(status_code=400, detail="Reset token has expired.")

    pwd_err = validate_password_strength(payload.new_password)
    if pwd_err:
        raise HTTPException(status_code=400, detail=pwd_err)

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.password_hash = hash_password(payload.new_password)
    record.used = True
    # Revoke existing active sessions after password reset
    db.query(UserSession).filter(UserSession.user_id == user.id).update({"is_revoked": True})
    db.commit()
    return {"message": "Password has been reset successfully. Please log in with your new password."}


@router.delete("/account")
def delete_account(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    for r in resumes:
        delete_private_resume_file(r.storage_path)

    db.delete(current_user)
    db.commit()
    response.delete_cookie(key=settings.SESSION_COOKIE_NAME, path="/")
    return {"message": "Your account, resumes, and personal data have been permanently deleted."}
