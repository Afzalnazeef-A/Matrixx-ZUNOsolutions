from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import Device, NetworkScan, Threat, ThreatRule, User
from app.schemas.threat import (
    ThreatResponse,
    ThreatRuleResponse,
    ThreatRuleUpdateRequest,
    ThreatStatusUpdateRequest,
)
from app.security.permissions import get_current_user
from app.services.notification_service import create_and_broadcast_alert
from app.services.packet_monitor import collect_traffic_telemetry
from app.services.threat_detection import ensure_default_threat_rules, run_threat_detection
from app.services.wifi_analysis import get_wifi_status

router = APIRouter(prefix="/api/threats", tags=["Threats"])


@router.get("", response_model=list[ThreatResponse])
def list_threats(
    severity: str | None = None,
    status_filter: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Threat)
    if severity:
        query = query.filter(Threat.severity == severity.upper())
    if status_filter:
        query = query.filter(Threat.status == status_filter)
    return [ThreatResponse.model_validate(t) for t in query.order_by(Threat.detected_at.desc()).all()]


@router.post("/analyze")
async def analyze_threats(
    interface_name: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    telemetry = collect_traffic_telemetry(interface_name=interface_name, sample_seconds=0.35)
    wifi = get_wifi_status()
    devices = db.query(Device).all()
    prev_scan = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).first()

    threats = run_threat_detection(
        db,
        devices=devices,
        newly_discovered_ids=[],
        telemetry=telemetry,
        wifi=wifi,
        previous_scan=prev_scan,
    )

    for t in threats:
        await create_and_broadcast_alert(
            db,
            device_id=t.device_id,
            category="Critical Threat" if t.severity in ("CRITICAL", "HIGH") else "Configuration Warning",
            severity=t.severity,
            title=t.title,
            affected_target=t.source_ip,
            possible_risk=t.description,
            recommended_remediation=t.recommended_action,
            evidence=t.evidence,
        )

    return {
        "telemetry": telemetry,
        "new_threats": [ThreatResponse.model_validate(t) for t in threats],
    }


@router.patch("/{threat_id}", response_model=ThreatResponse)
def update_threat_status(
    threat_id: int,
    payload: ThreatStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    threat = db.query(Threat).filter(Threat.id == threat_id).first()
    if not threat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Threat not found.")
    threat.status = payload.status
    db.commit()
    db.refresh(threat)
    return ThreatResponse.model_validate(threat)


@router.get("/rules", response_model=list[ThreatRuleResponse])
def get_threat_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rules = ensure_default_threat_rules(db)
    return [ThreatRuleResponse.model_validate(r) for r in rules]


@router.patch("/rules/{rule_id}", response_model=ThreatRuleResponse)
def update_threat_rule(
    rule_id: int,
    payload: ThreatRuleUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rule = db.query(ThreatRule).filter(ThreatRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Threat rule not found.")
    if payload.enabled is not None:
        rule.enabled = payload.enabled
    if payload.severity is not None:
        rule.severity = payload.severity
    if payload.threshold_value is not None:
        rule.threshold_value = payload.threshold_value
    db.commit()
    db.refresh(rule)
    return ThreatRuleResponse.model_validate(rule)
