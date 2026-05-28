import os
import httpx
from dotenv import load_dotenv


load_dotenv()


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self) -> None:
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    async def health(self) -> tuple[bool, str]:
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                models = response.json().get("models", [])
        except httpx.RequestError:
            return False, "Ollama is not reachable. Start Ollama and check OLLAMA_BASE_URL."
        except httpx.HTTPStatusError as exc:
            return False, f"Ollama returned HTTP {exc.response.status_code}."

        available = {item.get("name") for item in models}
        if self.model not in available:
            return False, f"Ollama is reachable, but model '{self.model}' was not found. Run: ollama pull {self.model}"
        return True, "Ollama is reachable and the configured model is available."

    async def chat(self, messages: list[dict[str, str]]) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.ConnectError as exc:
            raise OllamaError("Could not connect to Ollama. Is Ollama running?") from exc
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                raise OllamaError(f"Ollama model '{self.model}' was not found. Run: ollama pull {self.model}") from exc
            raise OllamaError(f"Ollama returned HTTP {exc.response.status_code}.") from exc
        except httpx.RequestError as exc:
            raise OllamaError("Ollama request failed. Check that Ollama is running locally.") from exc

        return data.get("message", {}).get("content", "")

