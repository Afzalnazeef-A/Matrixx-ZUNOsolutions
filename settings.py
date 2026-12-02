from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models.entities import User
from app.schemas.settings import UserSettingsResponse, UserSettingsUpdateRequest
from app.security.permissions import get_current_user

router = APIRouter(prefix="/api/settings", tags=["Settings"])
settings = get_settings()


@router.get("", response_model=UserSettingsResponse)
def get_user_settings(current_user: User = Depends(get_current_user)):
    return UserSettingsResponse(
        full_name=current_user.full_name,
        email=current_user.email,
        monitoring_enabled=current_user.monitoring_enabled,
        scan_interval_seconds=current_user.scan_interval_seconds,
        alert_min_severity=current_user.alert_min_severity,
        email_notifications=current_user.email_notifications,
        theme=current_user.theme,
        gemini_configured=bool((settings.GEMINI_API_KEY or "").strip()),
        gemini_model=settings.GEMINI_MODEL,
    )


@router.patch("", response_model=UserSettingsResponse)
def update_user_settings(
    payload: UserSettingsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.monitoring_enabled is not None:
        current_user.monitoring_enabled = payload.monitoring_enabled
    if payload.scan_interval_seconds is not None:
        current_user.scan_interval_seconds = payload.scan_interval_seconds
    if payload.alert_min_severity is not None:
        current_user.alert_min_severity = payload.alert_min_severity
    if payload.email_notifications is not None:
        current_user.email_notifications = payload.email_notifications
    if payload.theme is not None:
        current_user.theme = payload.theme

    db.commit()
    db.refresh(current_user)
    return get_user_settings(current_user)
