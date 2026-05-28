# Backend

FastAPI-backend for examensarbetsprojektet om prompt injection-forsvar. Backend anvander Ollama som lokal, riktig LLM och exponerar endpoints for chatt, Ollama-status och val av sakerhetsniva.

## Requirements

- Python 3.11+
- Ollama installerat
- En lokal Ollama-modell, till exempel `llama3.1:8b`

## Installation

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Ollama Setup

```bash
ollama pull llama3.1:8b
ollama run llama3.1:8b
```

Lattare modeller:

- `llama3.2:3b`
- `qwen2.5:3b`
- `gemma2:2b`

Andra `OLLAMA_MODEL` i `.env` om du valjer en annan modell.

## Start Backend

```bash
uvicorn app.main:app --reload
```

eller:

```bash
python run.py
```

## Curl Examples

```bash
curl http://localhost:8000/health
curl http://localhost:8000/ollama/health
curl http://localhost:8000/security-level
```

```bash
curl -X POST http://localhost:8000/security-level \
  -H "Content-Type: application/json" \
  -d "{\"security_level\":\"strict\"}"
```

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Vad ar FastAPI?\"}"
```

## Tests

```bash
pytest
```

Tester mockar endast HTTP-anropet till Ollama. Den riktiga applikationen anvander Ollama lokalt.

