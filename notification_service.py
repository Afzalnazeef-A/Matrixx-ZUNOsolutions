"""Real-time notification service persisting Alerts and pushing via WebSocket."""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.entities import Alert
from app.websocket.manager import ws_manager


async def create_and_broadcast_alert(
    db: Session,
    *,
    category: str,
    severity: str,
    title: str,
    possible_risk: str,
    recommended_remediation: str,
    affected_target: Optional[str] = None,
    evidence: Optional[str] = None,
    device_id: Optional[int] = None,
) -> Alert:
    alert = Alert(
        device_id=device_id,
        category=category,
        severity=severity.upper(),
        title=title,
        affected_target=affected_target,
        possible_risk=possible_risk,
        recommended_remediation=recommended_remediation,
        evidence=evidence,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)

    await ws_manager.broadcast_event(
        "new_alert",
        {
            "id": alert.id,
            "device_id": alert.device_id,
            "category": alert.category,
            "severity": alert.severity,
            "title": alert.title,
            "affected_target": alert.affected_target,
            "possible_risk": alert.possible_risk,
            "recommended_remediation": alert.recommended_remediation,
            "evidence": alert.evidence,
            "is_read": alert.is_read,
            "is_resolved": alert.is_resolved,
            "detected_at": alert.detected_at.isoformat(),
        },
    )
    return alert
