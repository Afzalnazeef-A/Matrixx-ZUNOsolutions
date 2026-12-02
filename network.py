from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import (
    Device,
    NetworkInterface,
    NetworkScan,
    ScanHistory,
    TrustedDevice,
    User,
)
from app.schemas.network import (
    NetworkCapabilitiesResponse,
    NetworkInterfaceInfo,
    NetworkScanRequest,
    NetworkScanSummary,
    WifiStatusInfo,
)
from app.security.permissions import get_current_user
from app.security.validation import validate_interface_name, validate_subnet_cidr
from app.services.network_discovery import (
    discover_local_devices,
    get_system_capabilities,
    list_network_interfaces,
)
from app.services.notification_service import create_and_broadcast_alert
from app.services.packet_monitor import collect_traffic_telemetry
from app.services.threat_detection import run_threat_detection
from app.services.vulnerability_engine import run_vulnerability_assessment
from app.services.wifi_analysis import get_wifi_status

router = APIRouter(prefix="/api/network", tags=["Network"])


def _compute_security_score(vulns, threats) -> float:
    deductions = 0.0
    weights = {"CRITICAL": 25.0, "HIGH": 15.0, "MEDIUM": 8.0, "LOW": 3.0, "INFORMATIONAL": 0.0}
    for v in vulns:
        if v.check_status == "detected":
            deductions += weights.get(v.severity, 0.0)
    for t in threats:
        deductions += weights.get(t.severity, 5.0) * 0.8
    return max(5.0, round(100.0 - min(deductions, 95.0), 1))


@router.get("/interfaces", response_model=list[NetworkInterfaceInfo])
def get_interfaces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interfaces = list_network_interfaces()
    for iface in interfaces:
        existing = db.query(NetworkInterface).filter(NetworkInterface.name == iface.name).first()
        if existing:
            existing.ip_address = iface.ip_address
            existing.netmask = iface.netmask
            existing.subnet_cidr = iface.subnet_cidr
            existing.mac_address = iface.mac_address
            existing.is_up = iface.is_up
            existing.is_wireless = iface.is_wireless
            existing.ssid = iface.ssid
            existing.security_type = iface.security_type
            existing.speed_mbps = iface.speed_mbps
            existing.last_checked_at = datetime.now(timezone.utc)
        else:
            db.add(NetworkInterface(**iface.model_dump()))
    db.commit()
    return interfaces


@router.get("/wifi", response_model=WifiStatusInfo)
def get_wifi(current_user: User = Depends(get_current_user)):
    return get_wifi_status()


@router.get("/capabilities", response_model=NetworkCapabilitiesResponse)
def get_capabilities(current_user: User = Depends(get_current_user)):
    return get_system_capabilities()


@router.post("/scan", response_model=NetworkScanSummary)
async def run_network_scan(
    payload: NetworkScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not payload.authorized_confirmation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Authorization confirmation is required before scanning any local network.",
        )

    iface_name = validate_interface_name(payload.interface_name)
    interfaces = list_network_interfaces()
    selected = next((i for i in interfaces if i.name == iface_name), None)
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Network interface '{iface_name}' was not found or has no active IPv4 address.",
        )

    subnet = validate_subnet_cidr(payload.subnet_cidr or selected.subnet_cidr or "")
    wifi = get_wifi_status()
    previous_scan = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).first()

    scan_id_str = f"MX-SCN-{uuid.uuid4().hex[:8].upper()}"
    scan_record = NetworkScan(
        scan_identifier=scan_id_str,
        user_id=current_user.id,
        interface_name=iface_name,
        subnet_cidr=subnet,
        ssid=wifi.ssid if wifi.available else selected.ssid,
        scan_type="full" if payload.port_scan else "discovery",
        status="running",
    )
    db.add(scan_record)
    db.commit()
    db.refresh(scan_record)

    discovered_list, scanner_mode, discovery_note = discover_local_devices(
        subnet_cidr=subnet,
        local_ip=selected.ip_address,
        port_scan=payload.port_scan,
    )

    trusted_macs = {
        td.mac_address.upper()
        for td in db.query(TrustedDevice).filter(TrustedDevice.user_id == current_user.id).all()
        if td.mac_address
    }

    now = datetime.now(timezone.utc)
    synced_devices: list[Device] = []
    newly_discovered_ids: list[int] = []

    for item in discovered_list:
        mac = item.get("mac_address")
        ip = item["ip_address"]
        existing = None
        if mac:
            existing = db.query(Device).filter(Device.mac_address == mac).first()
        if not existing:
            existing = db.query(Device).filter(Device.ip_address == ip).first()

        if existing:
            existing.ip_address = ip
            existing.mac_address = mac or existing.mac_address
            existing.hostname = item.get("hostname") or existing.hostname
            existing.vendor = item.get("vendor") or existing.vendor
            existing.interface_name = iface_name
            existing.status = "online"
            existing.open_ports = item.get("open_ports", [])
            existing.last_seen_at = now
            synced_devices.append(existing)
        else:
            is_trusted = bool(mac and mac.upper() in trusted_macs) or (ip == selected.ip_address)
            dev = Device(
                ip_address=ip,
                mac_address=mac,
                hostname=item.get("hostname"),
                vendor=item.get("vendor"),
                interface_name=iface_name,
                status="online",
                trust_status="trusted" if is_trusted else "unfamiliar",
                open_ports=item.get("open_ports", []),
                first_detected_at=now,
                last_seen_at=now,
            )
            db.add(dev)
            db.flush()
            newly_discovered_ids.append(dev.id)
            synced_devices.append(dev)

    db.commit()

    # Run Vulnerability & Threat Engines
    vulns = run_vulnerability_assessment(
        db,
        wifi=wifi,
        devices=synced_devices,
        scan_id=scan_record.id,
    )
    telemetry = collect_traffic_telemetry(interface_name=iface_name, sample_seconds=0.3)
    threats = run_threat_detection(
        db,
        devices=synced_devices,
        newly_discovered_ids=newly_discovered_ids,
        telemetry=telemetry,
        wifi=wifi,
        scan_id=scan_record.id,
        previous_scan=previous_scan,
    )

    score = _compute_security_score(vulns, threats)
    scan_record.status = "completed"
    scan_record.devices_found = len(synced_devices)
    scan_record.vulnerabilities_found = sum(1 for v in vulns if v.check_status == "detected")
    scan_record.threats_found = len(threats)
    scan_record.security_score = score
    scan_record.scanner_mode = scanner_mode
    scan_record.notes = discovery_note
    scan_record.completed_at = datetime.now(timezone.utc)

    db.add(
        ScanHistory(
            scan_id=scan_record.id,
            event_type="network_scan",
            security_score=score,
            devices_count=len(synced_devices),
            vulnerabilities_count=scan_record.vulnerabilities_found,
            threats_count=len(threats),
            details={"scanner_mode": scanner_mode, "packet_mode": telemetry.get("detection_source")},
        )
    )
    db.commit()
    db.refresh(scan_record)

    # Real-time WebSocket alerts for high-priority findings
    for t in threats:
        cat = "Suspicious Device" if t.threat_type == "unexpected_device" else "Critical Threat"
        await create_and_broadcast_alert(
            db,
            device_id=t.device_id,
            category=cat,
            severity=t.severity,
            title=t.title,
            affected_target=t.source_ip,
            possible_risk=t.description,
            recommended_remediation=t.recommended_action,
            evidence=t.evidence,
        )

    for v in vulns:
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

    return NetworkScanSummary.model_validate(scan_record)
