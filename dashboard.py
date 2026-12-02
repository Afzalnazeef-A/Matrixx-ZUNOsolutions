from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import Alert, Device, NetworkScan, Threat, User, Vulnerability
from app.schemas.alert import AlertResponse
from app.schemas.dashboard import ChartPoint, DashboardResponse
from app.security.permissions import get_current_user
from app.services.network_discovery import get_system_capabilities, list_network_interfaces
from app.services.wifi_analysis import get_wifi_status

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest_scan = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).first()
    scans_history = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).limit(10).all()
    devices = db.query(Device).all()
    vulns = db.query(Vulnerability).filter(Vulnerability.is_resolved == False).all()  # noqa: E712
    threats = db.query(Threat).filter(Threat.status == "active").all()
    active_alerts = (
        db.query(Alert)
        .filter(Alert.is_resolved == False)  # noqa: E712
        .order_by(Alert.detected_at.desc())
        .limit(8)
        .all()
    )
    total_active_alerts = db.query(Alert).filter(Alert.is_resolved == False).count()  # noqa: E712

    wifi = get_wifi_status()
    interfaces = list_network_interfaces()
    active_iface = next((i for i in interfaces if i.is_up and i.is_wireless), None) or next(
        (i for i in interfaces if i.is_up), None
    )
    caps = get_system_capabilities()

    security_score = latest_scan.security_score if latest_scan else 100.0
    critical_vulns_count = sum(1 for v in vulns if v.severity == "CRITICAL" and v.check_status == "detected")

    # Threat distribution by type
    threat_counts = Counter(t.threat_type for t in threats)
    threat_distribution = [
        ChartPoint(label=k.replace("_", " ").title(), value=float(v))
        for k, v in threat_counts.items()
    ] or [ChartPoint(label="No Active Threats", value=0.0)]

    # Device activity by trust status
    trust_counts = Counter(d.trust_status for d in devices)
    device_activity = [
        ChartPoint(label="Trusted", value=float(trust_counts.get("trusted", 0))),
        ChartPoint(label="Unfamiliar", value=float(trust_counts.get("unfamiliar", 0))),
        ChartPoint(label="Flagged", value=float(trust_counts.get("flagged", 0))),
    ]

    # Security score history
    score_history = [
        ChartPoint(
            label=s.started_at.strftime("%H:%M"),
            value=round(s.security_score, 1),
            secondary=float(s.devices_found),
        )
        for s in reversed(scans_history)
    ]

    # Vulnerability severity distribution
    sev_counts = Counter(v.severity for v in vulns if v.check_status == "detected")
    vulnerability_severity_distribution = [
        ChartPoint(label=sev, value=float(sev_counts.get(sev, 0)))
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"]
    ]

    return DashboardResponse(
        security_score=round(security_score, 1),
        current_ssid=wifi.ssid if wifi.available else (latest_scan.ssid if latest_scan else None),
        wifi_security_type=wifi.authentication if wifi.available else None,
        interface_status="UP" if active_iface else "DOWN",
        active_interface_name=active_iface.name if active_iface else None,
        connected_devices_count=len(devices),
        detected_threats_count=len(threats),
        critical_vulnerabilities_count=critical_vulns_count,
        active_alerts_count=total_active_alerts,
        last_scan_time=latest_scan.completed_at or latest_scan.started_at if latest_scan else None,
        monitoring_status="Active" if current_user.monitoring_enabled else "Paused",
        packet_capture_mode=caps.packet_capture_mode,
        threat_distribution=threat_distribution,
        device_activity=device_activity,
        security_score_history=score_history,
        vulnerability_severity_distribution=vulnerability_severity_distribution,
        recent_alerts=[AlertResponse.model_validate(a) for a in active_alerts],
    )
