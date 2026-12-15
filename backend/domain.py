"""Validated observations and incident inputs shared by the API and tools."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Service = Literal["booking", "payment", "inventory", "worker", "gateway", "notifications"]
Kind = Literal["log", "metric", "change", "dependency", "document", "history"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


def redact(value: str) -> str:
    value = re.sub(r"(?i)(bearer\s+)[^\s,;]+", r"\1[redacted]", value)
    return re.sub(
        r"""(?ix)(["']?(?:api[_-]?key|password|secret|token|authorization)["']?\s*[:=]\s*["']?)[^\s,;"'}]+""",
        r"\1[redacted]",
        value,
    )


class Evidence(Strict):
    id: str
    kind: Kind
    service: str
    text: str = Field(max_length=4000)
    at: str
    source: str
    request_id: str | None = None


class IncidentInput(Strict):
    scenario: str | None = Field(None, pattern=r"^TF-[0-9]{3}$")
    description: str = Field(default="", max_length=2000)
    service: Service = "booking"
    logs: list[str] = Field(default_factory=list, max_length=120)
    budget: int = Field(6, ge=1, le=9)

    @field_validator("description")
    @classmethod
    def sanitize_description(cls, value):
        return redact(value.strip())

    @field_validator("logs")
    @classmethod
    def sanitize_logs(cls, values):
        if any(len(line) > 1000 for line in values) or sum(len(s.encode()) for s in values) > 65536:
            raise ValueError("Upload limit is 64 KiB with 1000 characters per line")
        return [redact(line) for line in values if line.strip()]


class Hypothesis(Strict):
    cause: str
    supporting: list[str]
    contradicting: list[str] = Field(default_factory=list)
    summary: str
    confidence: Literal["high", "medium", "low"] = "medium"
