from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DeviceResponse(BaseModel):
    id: int
    ip_address: str
    mac_address: Optional[str] = None
    hostname: Optional[str] = None
    custom_name: Optional[str] = None
    vendor: Optional[str] = None
    device_type: str
    interface_name: Optional[str] = None
    status: str
    trust_status: str
    open_ports: List[int] = []
    os_hint: Optional[str] = None
    first_detected_at: datetime
    last_seen_at: datetime

    model_config = {"from_attributes": True}


class DeviceUpdateRequest(BaseModel):
    custom_name: Optional[str] = Field(default=None, max_length=120)
    trust_status: Optional[str] = Field(default=None, pattern="^(trusted|unfamiliar|flagged)$")
    device_type: Optional[str] = Field(default=None, max_length=64)
    notes: Optional[str] = Field(default=None, max_length=500)
