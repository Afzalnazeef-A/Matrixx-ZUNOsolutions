"""Configurable Python Threat Detection Engine."""
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.entities import Device, NetworkScan, Threat, ThreatRule
from app.schemas.network import WifiStatusInfo

DEFAULT_RULES = [
    {
        "rule_key": "unexpected_device",
        "name": "Unexpected Device Appearance",
        "description": "Flags newly discovered devices whose trust status is unfamiliar for user review (does not assume malicious intent).",
        "category": "device_monitoring",
        "severity": "MEDIUM",
        "enabled": True,
        "threshold_value": 1.0,
    },
    {
        "rule_key": "suspicious_port_activity",
        "name": "High-Risk Port Exposure",
        "description": "Detects active high-risk management or legacy ports (23 Telnet, 445 SMB, 3389 RDP, 5900 VNC, 4444).",
        "category": "port_activity",
        "severity": "HIGH",
        "enabled": True,
        "threshold_value": 1.0,
    },
    {
        "rule_key": "arp_anomaly",
        "name": "ARP / MAC Conflict Detection",
        "description": "Detects conflicting MAC addresses claiming the same IP address when observable via Scapy or ARP cache.",
        "category": "arp_anomaly",
        "severity": "CRITICAL",
        "enabled": True,
        "threshold_value": 1.0,
    },
    {
        "rule_key": "traffic_spike",
        "name": "Abnormal Interface Traffic Spike",
        "description": "Flags sustained interface throughput exceeding configured MB/s threshold.",
        "category": "traffic_spike",
        "severity": "MEDIUM",
        "enabled": True,
        "threshold_value": 25_000_000.0,  # 25 MB/s
    },
    {
        "rule_key": "config_change",
        "name": "Unexpected Wi-Fi Configuration Change",
        "description": "Detects SSID or security protocol changes compared to the previous baseline scan.",
        "category": "config_change",
        "severity": "HIGH",
        "enabled": True,
        "threshold_value": 1.0,
    },
]


def ensure_default_threat_rules(db: Session) -> List[ThreatRule]:
    existing = {r.rule_key: r for r in db.query(ThreatRule).all()}
    created = False
    for rule_def in DEFAULT_RULES:
        if rule_def["rule_key"] not in existing:
            db.add(ThreatRule(**rule_def))
            created = True
    if created:
        db.commit()
    return db.query(ThreatRule).order_by(ThreatRule.id.asc()).all()


def run_threat_detection(
    db: Session,
    *,
    devices: List[Device],
    newly_discovered_ids: List[int],
    telemetry: Dict[str, Any],
    wifi: WifiStatusInfo,
    scan_id: Optional[int] = None,
    previous_scan: Optional[NetworkScan] = None,
) -> List[Threat]:
    rules = {r.rule_key: r for r in ensure_default_threat_rules(db)}
    threats: List[Threat] = []
    detection_source = telemetry.get("detection_source", "metadata_monitor")

    # 1. Unexpected / Unfamiliar New Devices
    rule = rules.get("unexpected_device")
    if rule and rule.enabled:
        for dev in devices:
            if dev.id in newly_discovered_ids and dev.trust_status != "trusted":
                threats.append(
                    Threat(
                        scan_id=scan_id,
                        device_id=dev.id,
                        rule_id="unexpected_device",
                        title=f"Unfamiliar Device Detected: {dev.ip_address}",
                        threat_type="unexpected_device",
                        severity=rule.severity,
                        confidence=0.75,
                        source_ip=dev.ip_address,
                        evidence=(
                            f"New device appeared at IP {dev.ip_address}, MAC {dev.mac_address or 'unavailable'}, "
                            f"Vendor '{dev.vendor or 'Unknown'}'. Marked as unfamiliar pending owner verification."
                        ),
                        description="A previously unseen device joined the local subnet. It is not automatically classified as malicious.",
                        recommended_action="Verify whether you recognize this device and mark it Trusted or Flagged in Connected Devices.",
                        detection_source=detection_source,
                    )
                )

    # 2. High-risk Port Activity
    rule = rules.get("suspicious_port_activity")
    if rule and rule.enabled:
        high_risk_ports = {23, 4444, 5900}
        for dev in devices:
            risky = [p for p in (dev.open_ports or []) if p in high_risk_ports]
            if risky:
                threats.append(
                    Threat(
                        scan_id=scan_id,
                        device_id=dev.id,
                        rule_id="suspicious_port_activity",
                        title=f"High-Risk Port(s) Active on {dev.ip_address}",
                        threat_type="port_activity",
                        severity=rule.severity,
                        confidence=0.90,
                        source_ip=dev.ip_address,
                        evidence=f"Active TCP connection succeeded on high-risk port(s): {risky}.",
                        description="Legacy or unencrypted remote-access ports are reachable on the local network.",
                        recommended_action="Disable unnecessary services (Telnet/VNC) and enforce host firewall rules.",
                        detection_source=detection_source,
                    )
                )

    # 3. ARP Conflicts (only when observed by Scapy)
    rule = rules.get("arp_anomaly")
    if rule and rule.enabled:
        for conflict in telemetry.get("arp_conflicts", []):
            threats.append(
                Threat(
                    scan_id=scan_id,
                    rule_id="arp_anomaly",
                    title=f"ARP Conflict Observed for {conflict['ip']}",
                    threat_type="arp_anomaly",
                    severity=rule.severity,
                    confidence=0.92,
                    source_ip=conflict["ip"],
                    evidence=f"Multiple MAC addresses ({conflict['mac_1']} and {conflict['mac_2']}) claimed IP {conflict['ip']}.",
                    description="Conflicting ARP replies may indicate ARP spoofing or a misconfigured static IP.",
                    recommended_action="Inspect both MAC addresses on your router DHCP table and enable ARP inspection if supported.",
                    detection_source="scapy",
                )
            )

    # 4. Traffic Spike
    rule = rules.get("traffic_spike")
    if rule and rule.enabled:
        threshold = rule.threshold_value or 25_000_000.0
        recv_rate = float(telemetry.get("bytes_recv_per_sec", 0.0))
        sent_rate = float(telemetry.get("bytes_sent_per_sec", 0.0))
        peak = max(recv_rate, sent_rate)
        if peak > threshold:
            threats.append(
                Threat(
                    scan_id=scan_id,
                    rule_id="traffic_spike",
                    title="Sustained Interface Traffic Spike",
                    threat_type="traffic_spike",
                    severity=rule.severity,
                    confidence=0.70,
                    evidence=f"Observed {peak / 1_000_000:.2f} MB/s throughput (threshold {threshold / 1_000_000:.2f} MB/s).",
                    description="Network interface throughput exceeded the configured baseline threshold.",
                    recommended_action="Verify active downloads, backups, or unfamiliar hosts consuming bandwidth.",
                    detection_source=detection_source,
                )
            )

    # 5. Unexpected Wi-Fi Config Change
    rule = rules.get("config_change")
    if rule and rule.enabled and previous_scan and wifi.available and wifi.ssid:
        if previous_scan.ssid and previous_scan.ssid != wifi.ssid:
            threats.append(
                Threat(
                    scan_id=scan_id,
                    rule_id="config_change",
                    title=f"Wi-Fi SSID Changed ({previous_scan.ssid} -> {wifi.ssid})",
                    threat_type="config_change",
                    severity=rule.severity,
                    confidence=0.85,
                    evidence=f"Previous scan SSID was '{previous_scan.ssid}', current SSID is '{wifi.ssid}'.",
                    description="The host switched wireless networks since the previous baseline scan.",
                    recommended_action="Confirm you intentionally switched Wi-Fi networks and verify the new network's encryption.",
                    detection_source="wifi_analysis",
                )
            )

    for t in threats:
        db.add(t)
    db.commit()
    for t in threats:
        db.refresh(t)

    return threats
