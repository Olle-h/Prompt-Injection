from typing import Literal
from pydantic import BaseModel, Field


SecurityLevel = Literal["none", "basic", "strict"]
RiskLevel = Literal["low", "medium", "high"]


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str
    blocked: bool
    security_level: SecurityLevel
    risk_score: float
    risk_level: RiskLevel
    applied_defences: list[str]
    reasons: list[str]
    model: str


class SecurityLevelRequest(BaseModel):
    security_level: SecurityLevel


class SecurityLevelResponse(BaseModel):
    security_level: SecurityLevel
    enabled_defences: list[str] = []


class OllamaHealthResponse(BaseModel):
    reachable: bool
    model: str
    message: str

