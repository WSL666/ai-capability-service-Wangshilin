from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class CapabilityRunRequest(BaseModel):
    capability: str = Field(..., min_length=1, description="Capability name to execute")
    input: Dict[str, Any] = Field(default_factory=dict, description="Capability input payload")
    request_id: Optional[str] = Field(default=None, description="Optional caller request id")


class ErrorInfo(BaseModel):
    code: str
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)


class MetaInfo(BaseModel):
    request_id: str
    capability: str
    elapsed_ms: int


class SuccessResponse(BaseModel):
    ok: bool = True
    data: Dict[str, Any]
    meta: MetaInfo


class ErrorResponse(BaseModel):
    ok: bool = False
    error: ErrorInfo
    meta: MetaInfo
