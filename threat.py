from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ThreatResponse(BaseModel):
    id: int
    scan_id: Optional[int] = None
    device_id: Optional[int] = None
    rule_id: str
    title: str
    threat_type: str
    severity: str
    confidence: float
    source_ip: Optional[str] = None
    target_ip: Optional[str] = None
    evidence: str
    description: str
    recommended_action: str
    detection_source: str
    status: str
    detected_at: datetime

    model_config = {"from_attributes": True}


class ThreatRuleResponse(BaseModel):
    id: int
    rule_key: str
    name: str
    description: str
    category: str
    severity: str
    enabled: bool
    threshold_value: Optional[float] = None
    updated_at: datetime

    model_config = {"from_attributes": True}


class ThreatRuleUpdateRequest(BaseModel):
    enabled: Optional[bool] = None
    severity: Optional[str] = Field(default=None, pattern="^(CRITICAL|HIGH|MEDIUM|LOW|INFORMATIONAL)$")
    threshold_value: Optional[float] = Field(default=None, ge=0.0)


class ThreatStatusUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(active|mitigated|dismissed)$")
