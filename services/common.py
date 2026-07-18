from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ServiceStatus(str, Enum):
    passed = "pass"
    warning = "warning"
    failed = "fail"


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    title: str
    severity: ServiceStatus
    message: str
    field: str
    recommendation: str
    rule_type: str
    rule_pack_id: str
    rule_pack_version: str
    source_reference: str


class ServiceResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    service: str
    title: str
    service_version: str
    rule_pack_id: str
    rule_pack_version: str
    status: ServiceStatus
    checks_executed: int = Field(ge=0)
    duration_ms: float = Field(ge=0)
    findings: List[Finding]
