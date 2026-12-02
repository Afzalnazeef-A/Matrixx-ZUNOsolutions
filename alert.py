from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AlertResponse(BaseModel):
    id: int
    device_id: Optional[int] = None
    category: str
    severity: str
    title: str
    affected_target: Optional[str] = None
    possible_risk: str
    recommended_remediation: str
    evidence: Optional[str] = None
    is_read: bool
    is_resolved: bool
    detected_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AlertUpdateRequest(BaseModel):
    is_read: Optional[bool] = None
    is_resolved: Optional[bool] = None
