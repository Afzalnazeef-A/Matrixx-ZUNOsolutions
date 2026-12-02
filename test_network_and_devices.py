from unittest.mock import patch


def test_network_scan_and_device_trust_workflow(client, auth_headers, simulated_interfaces, simulated_wifi_wpa2):
    simulated_devices = [
        {
            "ip_address": "192.168.1.1",
            "mac_address": "B0:BE:76:11:22:33",
            "hostname": "router.local",
            "vendor": "TP-Link Technologies",
            "open_ports": [80, 443],
            "status": "online",
        },
        {
            "ip_address": "192.168.1.77",
            "mac_address": "EC:FA:BC:44:55:66",
            "hostname": "iot-sensor",
            "vendor": "Espressif Inc. (IoT)",
            "open_ports": [23],
            "status": "online",
        },
    ]

    with (
        patch("app.routes.network.list_network_interfaces", return_value=simulated_interfaces),
        patch("app.routes.network.get_wifi_status", return_value=simulated_wifi_wpa2),
        patch("app.routes.network.discover_local_devices", return_value=(simulated_devices, "mocked_test", None)),
        patch(
            "app.routes.network.collect_traffic_telemetry",
            return_value={
                "bytes_sent_per_sec": 1200.0,
                "bytes_recv_per_sec": 3400.0,
                "arp_conflicts": [],
                "detection_source": "metadata_monitor",
            },
        ),
    ):
        scan_res = client.post(
            "/api/network/scan",
            headers=auth_headers,
            json={"interface_name": "Wi-Fi", "subnet_cidr": "192.168.1.0/24", "port_scan": True},
        )
        assert scan_res.status_code == 200
        body = scan_res.json()
        assert body["devices_found"] == 2
        assert body["vulnerabilities_found"] >= 2  # Telnet 23 + WPA2 + Router HTTP 80
        assert body["security_score"] < 100.0

    # Verify unfamiliar device is NOT auto-labeled malicious
    devices_res = client.get("/api/devices", headers=auth_headers)
    assert devices_res.status_code == 200
    devices = devices_res.json()
    assert len(devices) == 2
    iot = next(d for d in devices if d["ip_address"] == "192.168.1.77")
    assert iot["trust_status"] == "unfamiliar"

    # Mark trusted and then remove trust
    trust_res = client.patch(
        f"/api/devices/{iot['id']}",
        headers=auth_headers,
        json={"trust_status": "trusted", "custom_name": "Living Room Sensor"},
    )
    assert trust_res.status_code == 200
    assert trust_res.json()["trust_status"] == "trusted"

    untrust_res = client.delete(f"/api/devices/{iot['id']}/trust", headers=auth_headers)
    assert untrust_res.status_code == 200
    assert untrust_res.json()["trust_status"] == "unfamiliar"
