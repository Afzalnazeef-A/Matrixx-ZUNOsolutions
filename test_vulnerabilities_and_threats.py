from unittest.mock import patch
from app.schemas.network import WifiStatusInfo
from app.services.threat_detection import run_threat_detection
from app.services.vulnerability_engine import run_vulnerability_assessment


def test_vulnerability_engine_reports_incomplete_when_wifi_unavailable(db_session):
    unavailable_wifi = WifiStatusInfo(
        available=False,
        limitation_note="Simulated Ethernet-only host without Wi-Fi adapter.",
    )
    findings = run_vulnerability_assessment(db_session, wifi=unavailable_wifi, devices=[])
    assert len(findings) == 1
    assert findings[0].check_status == "incomplete"
    assert findings[0].severity == "INFORMATIONAL"


def test_vulnerability_engine_detects_open_wifi_and_wep(db_session):
    open_wifi = WifiStatusInfo(
        available=True,
        ssid="SIMULATED_CAFE",
        authentication="Open",
        cipher="None",
        interface_name="Wi-Fi",
    )
    findings = run_vulnerability_assessment(db_session, wifi=open_wifi, devices=[])
    assert any(f.severity == "CRITICAL" and "Open" in f.name for f in findings)


def test_threat_detection_rules_toggle_and_arp_conflict(client, auth_headers, db_session, simulated_wifi_wpa2):
    rules_res = client.get("/api/threats/rules", headers=auth_headers)
    assert rules_res.status_code == 200
    rules = rules_res.json()
    assert len(rules) >= 5

    # Disable traffic_spike rule
    spike_rule = next(r for r in rules if r["rule_key"] == "traffic_spike")
    upd = client.patch(
        f"/api/threats/rules/{spike_rule['id']}",
        headers=auth_headers,
        json={"enabled": False},
    )
    assert upd.status_code == 200
    assert upd.json()["enabled"] is False

    # Simulated ARP conflict triggers CRITICAL threat
    threats = run_threat_detection(
        db_session,
        devices=[],
        newly_discovered_ids=[],
        telemetry={
            "detection_source": "scapy",
            "bytes_sent_per_sec": 0.0,
            "bytes_recv_per_sec": 0.0,
            "arp_conflicts": [
                {"ip": "192.168.1.1", "mac_1": "AA:AA:AA:AA:AA:01", "mac_2": "BB:BB:BB:BB:BB:02"}
            ],
        },
        wifi=simulated_wifi_wpa2,
    )
    assert len(threats) == 1
    assert threats[0].threat_type == "arp_anomaly"
    assert threats[0].severity == "CRITICAL"
