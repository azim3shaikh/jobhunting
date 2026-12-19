"""Ollama client for LLM inference."""

import json
import logging
from typing import Any, Dict, List, Optional, AsyncGenerator
from uuid import UUID

import httpx
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class OllamaError(Exception):
    """Ollama API error."""
    pass


class OllamaClient:
    """Async client for Ollama API."""

    def __init__(self, base_url: str = None, timeout: int = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout),
            )
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def list_models(self) -> List[Dict[str, Any]]:
        """List available models."""
        client = await self._get_client()
        response = await client.get("/api/tags")
        response.raise_for_status()
        return response.json().get("models", [])

    async def pull_model(self, model: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Pull a model."""
        client = await self._get_client()
        async with client.stream("POST", "/api/pull", json={"name": model}) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line:
                    yield json.loads(line)

    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        format: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
        stream: bool = False,
    ) -> Dict[str, Any]:
        """Generate completion."""
        client = await self._get_client()

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
        }

        if system:
            payload["system"] = system
        if format:
            payload["format"] = format
        if options:
            payload["options"] = options

        response = await client.post("/api/generate", json=payload)
        response.raise_for_status()

        if stream:
            # For streaming, return async generator
            async def stream_generator():
                async for line in response.aiter_lines():
                    if line:
                        yield json.loads(line)
            return stream_generator()

        return response.json()

    async def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        format: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
        stream: bool = False,
    ) -> Dict[str, Any]:
        """Chat completion."""
        client = await self._get_client()

        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
        }

        if format:
            payload["format"] = format
        if options:
            payload["options"] = options

        response = await client.post("/api/chat", json=payload)
        response.raise_for_status()

        if stream:
            async def stream_generator():
                async for line in response.aiter_lines():
                    if line:
                        yield json.loads(line)
            return stream_generator()

        return response.json()

    async def embeddings(self, model: str, prompt: str) -> List[float]:
        """Generate embeddings."""
        client = await self._get_client()
        response = await client.post("/api/embeddings", json={"model": model, "prompt": prompt})
        response.raise_for_status()
        return response.json().get("embedding", [])

    async def health_check(self) -> bool:
        """Check if Ollama is healthy."""
        try:
            client = await self._get_client()
            response = await client.get("/api/tags", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False


# Global client instance
_ollama_client: Optional[OllamaClient] = None


def get_ollama_client() -> OllamaClient:
    """Get or create global Ollama client."""
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient()
    return _ollama_client


async def close_ollama_client() -> None:
    """Close global Ollama client."""
    global _ollama_client
    if _ollama_client:
        await _ollama_client.close()
        _ollama_client = None