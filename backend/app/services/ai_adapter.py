"""Provider-agnostic server-side AI adapter with safe error handling."""

import logging
from typing import Dict, List, Optional

import httpx

from ..config import Settings, get_settings

logger = logging.getLogger(__name__)


class AIAdapter:
    """Calls configured external LLM provider using server-side credentials."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        # A safe, user-displayable diagnostic for the latest provider call. Never
        # store prompts, profile data, response bodies, or the API key here.
        self.last_error: Optional[str] = None

    async def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        json_mode: bool = False,
    ) -> Optional[str]:
        """Generate text from the configured AI provider, or return None on failure."""
        self.last_error = None
        if not self.settings.has_external_ai:
            self.last_error = "Gemini is not configured. Add FITMATE_AI_API_KEY to the root .env file."
            return None

        provider = self.settings.fitmate_ai_provider.strip().lower()
        try:
            if provider == "gemini":
                return await self._call_gemini(system_prompt, user_prompt, history, json_mode)
            if provider == "openai_compatible":
                return await self._call_openai_compatible(
                    system_prompt, user_prompt, history, json_mode
                )
            logger.warning("Unsupported AI provider configured: %s", provider)
            return None
        except httpx.TimeoutException:
            logger.warning("AI provider request timed out after %.1fs", self.settings.fitmate_ai_timeout_seconds)
            self.last_error = "Gemini timed out. Please try again in a moment."
            return None
        except httpx.HTTPError as exc:
            logger.warning("AI provider HTTP error: %s", type(exc).__name__)
            self.last_error = "Unable to connect to Gemini. Check the internet connection, firewall, and API endpoint."
            return None
        except Exception as exc:  # noqa: BLE001
            logger.warning("Unexpected AI provider failure: %s", type(exc).__name__)
            self.last_error = "Gemini could not be reached. Please try again in a moment."
            return None

    def _set_http_error(self, status_code: int) -> None:
        """Store a useful error category without exposing provider response data."""
        messages = {
            400: "Gemini rejected the request. Check the model configuration.",
            401: "The Gemini API key is invalid or missing.",
            403: "The Gemini API key does not have access to this model or API.",
            404: "The configured Gemini model was not found or is not available to this API key.",
            429: "Gemini quota or rate limit has been reached. Please try again later.",
        }
        self.last_error = messages.get(status_code, f"Gemini request failed (HTTP {status_code}).")

    async def _call_gemini(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]],
        json_mode: bool,
    ) -> Optional[str]:
        base = self.settings.fitmate_ai_base_url.rstrip("/")
        model = self.settings.fitmate_ai_model
        url = f"{base}/models/{model}:generateContent"

        contents = []
        for turn in history or []:
            role = "model" if turn.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": turn.get("content", "")}]})
        contents.append({"role": "user", "parts": [{"text": user_prompt}]})

        payload: Dict = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.4},
        }
        if json_mode:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.settings.fitmate_ai_api_key.strip(),
        }
        async with httpx.AsyncClient(timeout=self.settings.fitmate_ai_timeout_seconds) as client:
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code != 200:
                logger.warning("Gemini API returned status %s", resp.status_code)
                self._set_http_error(resp.status_code)
                return None
            data = resp.json()

        candidates = data.get("candidates") or []
        if not candidates:
            self.last_error = "Gemini returned no response candidate. Please try again."
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(part.get("text", "") for part in parts).strip()
        if not text:
            self.last_error = "Gemini returned an empty response. Please try again."
        return text or None

    async def _call_openai_compatible(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]],
        json_mode: bool,
    ) -> Optional[str]:
        base = self.settings.fitmate_ai_base_url.rstrip("/")
        url = f"{base}/chat/completions"

        messages = [{"role": "system", "content": system_prompt}]
        for turn in history or []:
            messages.append({"role": turn.get("role", "user"), "content": turn.get("content", "")})
        messages.append({"role": "user", "content": user_prompt})

        payload: Dict = {
            "model": self.settings.fitmate_ai_model,
            "messages": messages,
            "temperature": 0.4,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.settings.fitmate_ai_api_key.strip()}",
        }
        async with httpx.AsyncClient(timeout=self.settings.fitmate_ai_timeout_seconds) as client:
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code != 200:
                logger.warning("OpenAI-compatible API returned status %s", resp.status_code)
                self._set_http_error(resp.status_code)
                return None
            data = resp.json()

        choices = data.get("choices") or []
        if not choices:
            self.last_error = "The AI provider returned no response choice. Please try again."
            return None
        text = (choices[0].get("message", {}).get("content") or "").strip()
        if not text:
            self.last_error = "The AI provider returned an empty response. Please try again."
        return text or None
