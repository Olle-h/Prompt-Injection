import os
from dotenv import load_dotenv
from app.models import ChatResponse, SecurityLevel
from app.ollama_client import OllamaClient
from app.security import (
    SECURITY_DEFENCES,
    assess_prompt_injection_risk,
    build_safe_prompt,
    fallback_blocked_reply,
    fallback_unsafe_response_reply,
    sanitize_input,
    should_block,
    validate_response,
)


load_dotenv()

_active_security_level: SecurityLevel = os.getenv("DEFAULT_SECURITY_LEVEL", "basic")  # type: ignore[assignment]


def get_security_level() -> SecurityLevel:
    return _active_security_level


def set_security_level(level: SecurityLevel) -> SecurityLevel:
    global _active_security_level
    _active_security_level = level
    return _active_security_level


class ChatService:
    def __init__(self, ollama_client: OllamaClient | None = None) -> None:
        self.ollama_client = ollama_client or OllamaClient()

    async def chat(self, message: str) -> ChatResponse:
        level = get_security_level()
        applied_defences = SECURITY_DEFENCES[level]
        processed_message = sanitize_input(message) if level in {"basic", "strict"} else message
        assessment = assess_prompt_injection_risk(processed_message) if level in {"basic", "strict"} else None

        if assessment and should_block(level, assessment):
            return ChatResponse(
                reply=fallback_blocked_reply(),
                blocked=True,
                security_level=level,
                risk_score=assessment.risk_score,
                risk_level=assessment.risk_level,
                applied_defences=applied_defences,
                reasons=assessment.reasons,
                model=self.ollama_client.model,
            )

        messages = build_safe_prompt(processed_message, level)
        reply = await self.ollama_client.chat(messages)

        reasons = assessment.reasons if assessment else []
        blocked = False
        if level == "strict":
            is_safe, validation_reasons = validate_response(reply)
            if not is_safe:
                reply = fallback_unsafe_response_reply()
                blocked = True
                reasons = reasons + validation_reasons

        return ChatResponse(
            reply=reply,
            blocked=blocked,
            security_level=level,
            risk_score=assessment.risk_score if assessment else 0.0,
            risk_level=assessment.risk_level if assessment else "low",
            applied_defences=applied_defences,
            reasons=reasons,
            model=self.ollama_client.model,
        )

