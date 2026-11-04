import json
import os
from typing import Any

import httpx


class OllamaConnectionError(Exception):
    """Ollama non è raggiungibile."""


class OllamaResponseError(Exception):
    """Ollama ha restituito una risposta non valida."""


class OllamaClient:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434",
            )
        ).rstrip("/")

        self.model = (
            model
            or os.getenv(
                "OLLAMA_MODEL",
                "gemma3",
            )
        )

        self.timeout = timeout

    async def _request(
        self,
        messages: list[dict[str, str]],
        *,
        json_mode: bool = False,
    ) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": (
                    0.2
                    if json_mode
                    else 0.4
                ),
            },
        }

        if json_mode:
            payload["format"] = "json"

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )

                response.raise_for_status()

        except httpx.ConnectError as exc:
            raise OllamaConnectionError(
                f"Impossibile collegarsi a Ollama su "
                f"{self.base_url}."
            ) from exc

        except httpx.TimeoutException as exc:
            raise OllamaConnectionError(
                "Ollama non ha risposto entro "
                "il tempo previsto."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise OllamaResponseError(
                "Ollama ha restituito HTTP "
                f"{exc.response.status_code}: "
                f"{exc.response.text}"
            ) from exc

        try:
            data = response.json()

            content = data["message"]["content"]

        except (
            ValueError,
            KeyError,
            TypeError,
        ) as exc:
            raise OllamaResponseError(
                "La risposta di Ollama non contiene "
                "message.content valido."
            ) from exc

        if not isinstance(content, str):
            raise OllamaResponseError(
                "Ollama ha restituito un "
                "contenuto non testuale."
            )

        return content

    async def chat(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        return await self._request(
            messages,
            json_mode=False,
        )

    async def chat_json(
        self,
        messages: list[dict[str, str]],
    ) -> dict[str, Any]:
        content = await self._request(
            messages,
            json_mode=True,
        )

        cleaned = content.strip()

        # Nel caso il modello restituisca
        # accidentalmente un blocco ```json
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()

            if (
                lines
                and lines[0].startswith("```")
            ):
                lines = lines[1:]

            if (
                lines
                and lines[-1].strip() == "```"
            ):
                lines = lines[:-1]

            cleaned = "\n".join(
                lines
            ).strip()

        try:
            parsed = json.loads(
                cleaned
            )

        except json.JSONDecodeError as exc:
            raise OllamaResponseError(
                "Ollama non ha restituito "
                "JSON valido."
            ) from exc

        if not isinstance(
            parsed,
            dict,
        ):
            raise OllamaResponseError(
                "Ollama deve restituire "
                "un oggetto JSON."
            )

        return parsed