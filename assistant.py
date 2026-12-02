from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    include_live_context: bool = True


class AssistantChatResponse(BaseModel):
    id: int
    role: str
    message: str
    model_used: Optional[str] = None
    gemini_configured: bool
    context_summary: Optional[Dict[str, Any]] = None
    created_at: datetime
