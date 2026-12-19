"""Validated public data contracts."""
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4
from pydantic import BaseModel, ConfigDict, Field

class RuntimeMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["1.0.0"] = "1.0.0"
    reasoning_mode: Literal["fast", "balanced", "deep"] = "balanced"
    active_experts: list[str] = Field(
        default_factory=lambda: ["planner", "analyst", "validator"],
        min_length=1,
        max_length=16,
    )
    compute_policy: Literal["bounded", "standard"] = "bounded"
    context: dict[str, str] = Field(default_factory=dict, max_length=32)
    retention_days: int = Field(default=30, ge=1, le=365)

class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task: str = Field(min_length=1, max_length=20000)
    metadata: RuntimeMetadata = Field(default_factory=RuntimeMetadata)

class AgentResult(BaseModel):
    agent_id: str
    status: Literal["completed", "failed"]
    output: str
    duration_ms: float

class RunRecord(BaseModel):
    trace_id: str = Field(default_factory=lambda: str(uuid4()))
    task: str
    status: Literal["completed", "partial", "failed"]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    results: list[AgentResult]
    metadata: RuntimeMetadata
    summary: str

class Event(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    trace_id: str
    kind: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict[str, Any] = Field(default_factory=dict)
