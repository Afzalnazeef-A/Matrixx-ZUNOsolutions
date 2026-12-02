def test_register_login_and_me(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "secops@matrixx.local",
            "full_name": "SecOps Lead",
            "password": "SecurePass987!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["email"] == "secops@matrixx.local"
    assert "access_token" in data

    # Duplicate email fails
    dup = client.post(
        "/api/auth/register",
        json={
            "email": "secops@matrixx.local",
            "full_name": "SecOps Lead",
            "password": "SecurePass987!",
        },
    )
    assert dup.status_code == 409

    # Login succeeds
    login = client.post(
        "/api/auth/login",
        json={"email": "secops@matrixx.local", "password": "SecurePass987!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["full_name"] == "SecOps Lead"


def test_forgot_and_reset_password(client, auth_headers):
    forgot = client.post("/api/auth/forgot-password", json={"email": "analyst@matrixx.local"})
    assert forgot.status_code == 200
    token_preview = forgot.json()["reset_token_preview"]
    assert token_preview

    reset = client.post(
        "/api/auth/reset-password",
        json={
            "email": "analyst@matrixx.local",
            "reset_token": token_preview,
            "new_password": "NewStrongPassword456!",
        },
    )
    assert reset.status_code == 200

    login = client.post(
        "/api/auth/login",
        json={"email": "analyst@matrixx.local", "password": "NewStrongPassword456!"},
    )
    assert login.status_code == 200
