from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any, Optional

from prompts import CHAT_PROMPT_TEMPLATE, SYSTEM_PROMPT, construct_fix_prompt

from .conversation import ConversationManager


@dataclass
class AgentResponse:
    thought_process: str
    fix_code: str
    explanation: str
    error_category: str
    raw_text: str
    fallback_used: bool = False


class GeminiCompilerAgent:
    """Gemini-backed agent responsible for error analysis and code fix responses."""

    def __init__(
        self,
        *,
        model_name: str = "gemini-2.5-flash",
        api_key: Optional[str] = None,
        client: Any = None,
    ) -> None:
        self.model_name = model_name
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._client = client

    def _build_client(self) -> Any:
        if self._client is not None:
            return self._client

        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        try:
            from google import genai
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("google-genai package is not installed.") from exc

        self._client = genai.Client(api_key=self.api_key)
        return self._client

    def _extract_json(self, text: str) -> dict[str, Any]:
        cleaned = (text or "").strip()
        if not cleaned:
            raise ValueError("Empty model response")

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        code_block_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
        if code_block_match:
            return json.loads(code_block_match.group(1))

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])

        raise ValueError("No valid JSON object found in model response")

    def _to_agent_response(self, payload: dict[str, Any], raw_text: str, source_code: str) -> AgentResponse:
        return AgentResponse(
            thought_process=str(payload.get("thought_process", "No reasoning provided.")).strip(),
            fix_code=str(payload.get("fix_code", source_code)).strip() or source_code,
            explanation=str(payload.get("explanation", "No explanation provided.")).strip(),
            error_category=str(payload.get("error_category", "Other")).strip() or "Other",
            raw_text=raw_text,
            fallback_used=False,
        )

    def _fallback_response(self, source_code: str, reason: str, raw_text: str = "") -> AgentResponse:
        return AgentResponse(
            thought_process="Model response fallback triggered due to an upstream failure.",
            fix_code=source_code,
            explanation=f"Could not produce an AI fix safely: {reason}",
            error_category="API Failure",
            raw_text=raw_text,
            fallback_used=True,
        )

    def generate_fix(
        self,
        *,
        source_code: str,
        error_log: str,
        conversation_manager: ConversationManager,
        session_id: str,
        rag_context: str = "No context available.",
    ) -> AgentResponse:
        history = conversation_manager.format_history(session_id=session_id, max_messages=8)
        prompt = construct_fix_prompt(
            source_code=source_code,
            error_log=error_log,
            rag_context=rag_context,
        )
        final_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"CONVERSATION HISTORY:\n{history}\n\n"
            f"{prompt}"
        )

        try:
            client = self._build_client()
            response = client.models.generate_content(
                model=self.model_name,
                contents=final_prompt,
            )
            raw_text = getattr(response, "text", "") or ""
        except Exception as exc:
            return self._fallback_response(source_code=source_code, reason=str(exc))

        try:
            payload = self._extract_json(raw_text)
            return self._to_agent_response(payload=payload, raw_text=raw_text, source_code=source_code)
        except Exception as exc:
            return self._fallback_response(source_code=source_code, reason=f"JSON parsing failed: {exc}", raw_text=raw_text)

    def answer_chat(
        self,
        *,
        user_query: str,
        conversation_manager: ConversationManager,
        session_id: str,
    ) -> str:
        history = conversation_manager.format_history(session_id=session_id, max_messages=8)
        prompt = CHAT_PROMPT_TEMPLATE.format(history=history, user_query=user_query)

        try:
            client = self._build_client()
            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            text = (getattr(response, "text", "") or "").strip()
            if not text:
                return "I could not generate a response right now."
            return text
        except Exception:
            return "I could not reach the Gemini service right now. Please try again."
