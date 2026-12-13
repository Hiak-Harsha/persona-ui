import base64
import json
from dataclasses import dataclass
from typing import Any, Optional

import httpx

from app.core.config import get_settings


@dataclass
class AIResponse:
    content: str
    provider: str
    model: str
    parsed_json: Optional[dict[str, Any]] = None
    fallback_used: bool = False


class AIProviderClient:
    """Provider-independent AI abstraction supporting local Ollama and deterministic fallbacks."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_ollama_available(self) -> bool:
        try:
            with httpx.Client(timeout=2.0) as client:
                resp = client.get(f"{self.settings.OLLAMA_BASE_URL}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False

    def generate_structured(
        self,
        prompt: str,
        system: str = "",
        fallback_payload: Optional[dict[str, Any]] = None,
    ) -> AIResponse:
        if self.settings.AI_PROVIDER == "ollama":
            try:
                with httpx.Client(timeout=20.0) as client:
                    resp = client.post(
                        f"{self.settings.OLLAMA_BASE_URL}/api/generate",
                        json={
                            "model": self.settings.OLLAMA_MODEL,
                            "prompt": f"{system}\n\n{prompt}".strip(),
                            "format": "json",
                            "stream": False,
                        },
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        raw_text = data.get("response", "{}")
                        parsed = json.loads(raw_text)
                        return AIResponse(
                            content=raw_text,
                            provider="ollama",
                            model=self.settings.OLLAMA_MODEL,
                            parsed_json=parsed,
                            fallback_used=False,
                        )
            except Exception:
                pass

        payload = fallback_payload or {}
        return AIResponse(
            content=json.dumps(payload),
            provider="deterministic",
            model="heuristic-v1",
            parsed_json=payload,
            fallback_used=True,
        )

    def analyze_image(
        self,
        image_bytes: bytes,
        prompt: str,
        fallback_payload: Optional[dict[str, Any]] = None,
    ) -> AIResponse:
        """Analyze an image using a local vision-capable Ollama model, falling back cleanly if unavailable."""
        if self.settings.AI_PROVIDER == "ollama":
            try:
                b64 = base64.b64encode(image_bytes).decode("ascii")
                with httpx.Client(timeout=25.0) as client:
                    resp = client.post(
                        f"{self.settings.OLLAMA_BASE_URL}/api/generate",
                        json={
                            "model": self.settings.OLLAMA_VISION_MODEL,
                            "prompt": prompt,
                            "images": [b64],
                            "format": "json",
                            "stream": False,
                        },
                    )
                    if resp.status_code == 200:
                        raw_text = resp.json().get("response", "{}")
                        parsed = json.loads(raw_text)
                        return AIResponse(
                            content=raw_text,
                            provider="ollama_vision",
                            model=self.settings.OLLAMA_VISION_MODEL,
                            parsed_json=parsed,
                            fallback_used=False,
                        )
            except Exception:
                pass

        payload = fallback_payload or {}
        return AIResponse(
            content=json.dumps(payload),
            provider="pillow_deterministic",
            model="pixel-quantizer-v1",
            parsed_json=payload,
            fallback_used=True,
        )


def get_ai_client() -> AIProviderClient:
    return AIProviderClient()
