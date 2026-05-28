# LLM Prompt Injection Study

## Krav

- Python 3.11+
- Node.js och npm
- Ollama installerat

## 1. Starta Ollama

Hamta modellen:

```bash
ollama pull llama3.1:8b
```

Starta Ollama/modellen:

```bash
ollama run llama3.1:8b
```

Det går att byta modell till exempelvis `llama3.2:3b` och uppdatera `backend/.env`.

## 2. Starta backend

```bash
cd backend
python -m venv .venv
```

Windows:

```bash
source .venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Installera beroenden:

```bash
pip install -r requirements.txt
```

Skapa `.env`:

Windows:

```bash
copy .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Starta backend:

```bash
python run.py
```

Starta frontend:

```bash
cd frontend
npm install
npm run dev
```