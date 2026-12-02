from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from app.schemas.alert import AlertResponse


class ChartPoint(BaseModel):
    label: str
    value: float
    secondary: Optional[float] = None


class DashboardResponse(BaseModel):
    security_score: float
    current_ssid: Optional[str] = None
    wifi_security_type: Optional[str] = None
    interface_status: str
    active_interface_name: Optional[str] = None
    connected_devices_count: int
    detected_threats_count: int
    critical_vulnerabilities_count: int
    active_alerts_count: int
    last_scan_time: Optional[datetime] = None
    monitoring_status: str
    packet_capture_mode: str
    threat_distribution: List[ChartPoint]
    device_activity: List[ChartPoint]
    security_score_history: List[ChartPoint]
    vulnerability_severity_distribution: List[ChartPoint]
    recent_alerts: List[AlertResponse]
