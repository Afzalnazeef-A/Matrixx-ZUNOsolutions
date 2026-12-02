from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import Alert, User
from app.schemas.alert import AlertResponse, AlertUpdateRequest
from app.security.permissions import get_current_user

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=list[AlertResponse])
def list_alerts(
    severity: str | None = None,
    category: str | None = None,
    unread_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity.upper())
    if category:
        query = query.filter(Alert.category == category)
    if unread_only:
        query = query.filter(Alert.is_read == False)  # noqa: E712
    return [AlertResponse.model_validate(a) for a in query.order_by(Alert.detected_at.desc()).all()]


@router.patch("/{alert_id}", response_model=AlertResponse)
def update_alert(
    alert_id: int,
    payload: AlertUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")

    if payload.is_read is not None:
        alert.is_read = payload.is_read
    if payload.is_resolved is not None:
        alert.is_resolved = payload.is_resolved
        alert.resolved_at = datetime.now(timezone.utc) if payload.is_resolved else None

    db.commit()
    db.refresh(alert)
    return AlertResponse.model_validate(alert)


@router.post("/read-all")
def mark_all_alerts_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    updated = db.query(Alert).filter(Alert.is_read == False).update({"is_read": True})  # noqa: E712
    db.commit()
    return {"marked_read": updated}
