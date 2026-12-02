def test_unauthorized_access_blocked(client):
    res = client.get("/api/dashboard")
    assert res.status_code == 401


def test_invalid_subnet_rejected(client, auth_headers):
    # Oversized /8 subnet or command injection attempt must be rejected
    res = client.post(
        "/api/network/scan",
        headers=auth_headers,
        json={"interface_name": "Wi-Fi; rm -rf /", "subnet_cidr": "10.0.0.0/8"},
    )
    assert res.status_code == 400


def test_nonexistent_device_404(client, auth_headers):
    res = client.get("/api/devices/99999", headers=auth_headers)
    assert res.status_code == 404
