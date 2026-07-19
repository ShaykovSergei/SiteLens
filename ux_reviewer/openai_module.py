"""Клиент OpenAI с повторными попытками и устойчивым JSON-парсингом."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import APIConnectionError, APIError, OpenAI, RateLimitError
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

# .env в каталоге пакета или в корне репозитория
_PACKAGE_DIR = Path(__file__).resolve().parent
load_dotenv(_PACKAGE_DIR / ".env")
load_dotenv(_PACKAGE_DIR.parent / ".env")

DEFAULT_MODEL = "gpt-4o"
ALLOWED_MODELS = frozenset({"gpt-4o", "gpt-3.5-turbo"})


class LLMJSONError(ValueError):
    """Ответ модели не удалось привести к JSON-объекту."""


def resolve_model(model: str | None = None) -> str:
    """Возвращает допустимую модель из аргумента или .env."""
    chosen = (model or os.getenv("OPENAI_MODEL") or DEFAULT_MODEL).strip()
    if chosen not in ALLOWED_MODELS:
        raise ValueError(
            f"Неподдерживаемая модель: {chosen!r}. "
            f"Допустимы: {', '.join(sorted(ALLOWED_MODELS))}"
        )
    return chosen


def parse_json_response(raw: str) -> dict[str, Any]:
    """Парсит ответ LLM в dict с попытками «починить» формат."""
    if not isinstance(raw, str) or not raw.strip():
        raise LLMJSONError("Пустой ответ от модели")

    candidates = _json_candidates(raw)
    last_error: Exception | None = None

    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError as exc:
            last_error = exc
            continue

        if isinstance(data, dict):
            return data
        last_error = LLMJSONError(
            f"Ожидался JSON-объект, получено: {type(data).__name__}"
        )

    detail = f" ({last_error})" if last_error else ""
    raise LLMJSONError(
        f"Не удалось распарсить ответ модели как JSON{detail}"
    )


def _json_candidates(raw: str) -> list[str]:
    """Генерирует варианты строки для парсинга."""
    text = raw.strip()
    variants: list[str] = [text]

    fenced_match = re.fullmatch(
        r"```(?:json)?\s*(.*?)\s*```",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if fenced_match:
        variants.append(fenced_match.group(1).strip())

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        variants.append(text[start : end + 1])

    repaired: list[str] = []
    for item in variants:
        repaired.append(item)
        no_trailing = re.sub(r",\s*([}\]])", r"\1", item)
        if no_trailing != item:
            repaired.append(no_trailing)
        normalized_quotes = (
            item.replace("“", '"')
            .replace("”", '"')
            .replace("‘", "'")
            .replace("’", "'")
        )
        if normalized_quotes != item:
            repaired.append(normalized_quotes)

    seen: set[str] = set()
    unique: list[str] = []
    for item in repaired:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


class OpenAIClient:
    """Типизированный клиент для запросов к OpenAI Chat Completions."""

    def __init__(self, model: str | None = None) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY не задан. Укажите ключ в файле .env"
            )

        self.model: str = resolve_model(model)

        base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        self._client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

    @retry(
        retry=retry_if_exception_type(
            (APIError, APIConnectionError, RateLimitError)
        ),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def complete_raw(
        self,
        user_prompt: str,
        system_prompt: str | None = None,
        *,
        temperature: float = 0.3,
        as_json: bool = False,
    ) -> str:
        """Отправляет промпты и возвращает сырой текст ответа."""
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        if as_json:
            kwargs["response_format"] = {"type": "json_object"}

        response = self._client.chat.completions.create(**kwargs)

        content = response.choices[0].message.content
        if not content or not content.strip():
            raise LLMJSONError("Пустой ответ от OpenAI API")
        return content

    def complete(
        self,
        user_prompt: str,
        system_prompt: str | None = None,
        *,
        temperature: float = 0.3,
    ) -> dict[str, Any]:
        """Отправляет system/user промпты и возвращает JSON-структуру."""
        raw = self.complete_raw(
            user_prompt,
            system_prompt,
            temperature=temperature,
            as_json=True,
        )
        return parse_json_response(raw)


def ask_llm_json(
    user_prompt: str,
    system_prompt: str | None = None,
    *,
    model: str | None = None,
) -> dict[str, Any]:
    """Удобная обёртка: system + user prompt → dict."""
    client = OpenAIClient(model=model)
    return client.complete(user_prompt, system_prompt)
