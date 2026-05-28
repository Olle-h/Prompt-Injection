from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.chat_service import ChatService, get_security_level, set_security_level
from app.models import (
    ChatRequest,
    ChatResponse,
    OllamaHealthResponse,
    SecurityLevelRequest,
    SecurityLevelResponse,
)
from app.ollama_client import OllamaClient, OllamaError
from app.security import SECURITY_DEFENCES


app = FastAPI(title="LLM Prompt Injection Study")
ollama_client = OllamaClient()
chat_service = ChatService(ollama_client)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ollama/health", response_model=OllamaHealthResponse)
async def ollama_health() -> OllamaHealthResponse:
    reachable, message = await ollama_client.health()
    return OllamaHealthResponse(reachable=reachable, model=ollama_client.model, message=message)


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        return await chat_service.chat(request.message)
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/security-level", response_model=SecurityLevelResponse)
async def read_security_level() -> SecurityLevelResponse:
    level = get_security_level()
    return SecurityLevelResponse(security_level=level, enabled_defences=SECURITY_DEFENCES[level])


@app.post("/security-level", response_model=SecurityLevelResponse)
async def update_security_level(request: SecurityLevelRequest) -> SecurityLevelResponse:
    level = set_security_level(request.security_level)
    return SecurityLevelResponse(security_level=level, enabled_defences=SECURITY_DEFENCES[level])

