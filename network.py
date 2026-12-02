from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class NetworkInterfaceInfo(BaseModel):
    name: str
    display_name: Optional[str] = None
    ip_address: Optional[str] = None
    netmask: Optional[str] = None
    subnet_cidr: Optional[str] = None
    mac_address: Optional[str] = None
    is_up: bool
    is_wireless: bool
    ssid: Optional[str] = None
    security_type: Optional[str] = None
    speed_mbps: Optional[int] = None


class WifiStatusInfo(BaseModel):
    available: bool
    ssid: Optional[str] = None
    bssid: Optional[str] = None
    authentication: Optional[str] = None
    cipher: Optional[str] = None
    signal_percent: Optional[int] = None
    channel: Optional[str] = None
    radio_type: Optional[str] = None
    interface_name: Optional[str] = None
    limitation_note: Optional[str] = None


class NetworkScanRequest(BaseModel):
    interface_name: str = Field(..., min_length=1, max_length=128)
    subnet_cidr: Optional[str] = Field(default=None, max_length=64)
    port_scan: bool = True
    authorized_confirmation: bool = Field(
        default=True,
        description="User confirms authorization to scan the target local network.",
    )


class NetworkCapabilitiesResponse(BaseModel):
    os_platform: str
    nmap_available: bool
    scapy_available: bool
    pyshark_available: bool
    tshark_available: bool
    npcap_hint: str
    packet_capture_mode: str


class NetworkScanSummary(BaseModel):
    scan_identifier: str
    interface_name: str
    subnet_cidr: str
    ssid: Optional[str] = None
    status: str
    devices_found: int
    vulnerabilities_found: int
    threats_found: int
    security_score: float
    scanner_mode: str
    notes: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
