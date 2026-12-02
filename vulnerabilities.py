from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import Device, User, Vulnerability
from app.schemas.vulnerability import VulnerabilityResponse, VulnerabilityScanRequest
from app.security.permissions import get_current_user
from app.services.notification_service import create_and_broadcast_alert
from app.services.vulnerability_engine import run_vulnerability_assessment
from app.services.wifi_analysis import get_wifi_status

router = APIRouter(prefix="/api/vulnerabilities", tags=["Vulnerabilities"])


@router.get("", response_model=list[VulnerabilityResponse])
def list_vulnerabilities(
    severity: str | None = None,
    include_resolved: bool = True,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Vulnerability)
    if severity:
        query = query.filter(Vulnerability.severity == severity.upper())
    if not include_resolved:
        query = query.filter(Vulnerability.is_resolved == False)  # noqa: E712
    return [
        VulnerabilityResponse.model_validate(v)
        for v in query.order_by(Vulnerability.detected_at.desc()).all()
    ]


@router.post("/scan", response_model=list[VulnerabilityResponse])
async def scan_vulnerabilities(
    payload: VulnerabilityScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wifi = get_wifi_status()
    devices = db.query(Device).all()
    findings = run_vulnerability_assessment(
        db,
        wifi=wifi,
        devices=devices,
        provided_wifi_security=payload.provided_wifi_security,
        provided_password_strength=payload.provided_password_strength,
    )

    for v in findings:
        if v.check_status == "detected" and v.severity in ("CRITICAL", "HIGH"):
            await create_and_broadcast_alert(
                db,
                device_id=v.device_id,
                category="Network Vulnerability",
                severity=v.severity,
                title=v.name,
                affected_target=v.affected_target,
                possible_risk=v.potential_impact,
                recommended_remediation=v.recommended_solution,
                evidence=v.evidence,
            )

    return [VulnerabilityResponse.model_validate(f) for f in findings]


@router.patch("/{vuln_id}/resolve", response_model=VulnerabilityResponse)
def resolve_vulnerability(
    vuln_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    vuln = db.query(Vulnerability).filter(Vulnerability.id == vuln_id).first()
    if not vuln:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vulnerability not found.")
    vuln.is_resolved = not vuln.is_resolved
    db.commit()
    db.refresh(vuln)
    return VulnerabilityResponse.model_validate(vuln)
