from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ReportGenerateRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=200)
    scan_identifier: Optional[str] = Field(default=None, max_length=64)


class SecurityReportResponse(BaseModel):
    id: int
    report_identifier: str
    scan_identifier: Optional[str] = None
    title: str
    ssid: Optional[str] = None
    security_score: float
    total_devices: int
    total_vulnerabilities: int
    total_threats: int
    total_alerts: int
    summary_payload: Dict[str, Any]
    generated_at: datetime

    model_config = {"from_attributes": True}
