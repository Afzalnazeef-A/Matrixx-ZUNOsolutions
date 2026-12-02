import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.schemas.network import NetworkInterfaceInfo, WifiStatusInfo
from app.services.threat_detection import ensure_default_threat_rules

SQLALCHEMY_TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    ensure_default_threat_rules(db)
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    res = client.post(
        "/api/auth/register",
        json={
            "email": "analyst@matrixx.local",
            "full_name": "MATRIXX Analyst",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def simulated_wifi_wpa2():
    """SIMULATED TEST FIXTURE: Clearly labeled mock Wi-Fi adapter response."""
    return WifiStatusInfo(
        available=True,
        ssid="SIMULATED_CORP_WIFI",
        bssid="AA:BB:CC:11:22:33",
        authentication="WPA2-Personal",
        cipher="CCMP",
        signal_percent=88,
        channel="36",
        radio_type="802.11ax",
        interface_name="Wi-Fi",
    )


@pytest.fixture
def simulated_interfaces():
    """SIMULATED TEST FIXTURE: Mock network interface list."""
    return [
        NetworkInterfaceInfo(
            name="Wi-Fi",
            display_name="Wi-Fi",
            ip_address="192.168.1.50",
            netmask="255.255.255.0",
            subnet_cidr="192.168.1.0/24",
            mac_address="AA:BB:CC:DD:EE:01",
            is_up=True,
            is_wireless=True,
            ssid="SIMULATED_CORP_WIFI",
            security_type="WPA2-Personal",
            speed_mbps=866,
        )
    ]
