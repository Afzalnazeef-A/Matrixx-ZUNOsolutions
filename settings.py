from typing import Optional
from pydantic import BaseModel, Field


class UserSettingsResponse(BaseModel):
    full_name: str
    email: str
    monitoring_enabled: bool
    scan_interval_seconds: int
    alert_min_severity: str
    email_notifications: bool
    theme: str
    gemini_configured: bool
    gemini_model: str


class UserSettingsUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    monitoring_enabled: Optional[bool] = None
    scan_interval_seconds: Optional[int] = Field(default=None, ge=30, le=86400)
    alert_min_severity: Optional[str] = Field(
        default=None,
        pattern="^(CRITICAL|HIGH|MEDIUM|LOW|INFORMATIONAL)$",
    )
    email_notifications: Optional[bool] = None
    theme: Optional[str] = Field(default=None, pattern="^(cyber-dark|deep-navy|high-contrast)$")
