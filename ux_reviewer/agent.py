"""UX Reviewer — анализ текста сайта и генерация UX-отчёта."""

from __future__ import annotations

import json
import re
import sys
from typing import Any, TypedDict
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from openai import APIConnectionError, APIError, RateLimitError

from openai_module import LLMJSONError, ask_llm_json

REQUIRED_KEYS = ("pros", "cons", "recommendations")
KEY_ALIASES: dict[str, tuple[str, ...]] = {
    "pros": ("pros", "pluses", "strengths", "advantages", "плюсы"),
    "cons": ("cons", "minuses", "weaknesses", "drawbacks", "минусы"),
    "recommendations": (
        "recommendations",
        "recs",
        "suggestions",
        "improvements",
        "рекомендации",
    ),
}


class UXReport(TypedDict):
    pros: list[str]
    cons: list[str]
    recommendations: list[str]


class ReportValidationError(ValueError):
    """Ответ LLM не соответствует ожидаемой схеме UX-отчёта."""


SYSTEM_PROMPT = """Ты senior UX-эксперт. Аудируешь страницу ТОЛЬКО по извлечённому тексту HTML
(визуал, цвета и реальный layout тебе недоступны — выводи их только если они явно следует из текста/порядка блоков).

Правила ответа:
1. Верни РОВНО один JSON-объект и ничего кроме него.
2. Без markdown, без блоков ```, без текста до или после JSON.
3. Верхний уровень — только три ключа: "pros", "cons", "recommendations".
4. Каждое значение — массив непустых строк на русском.
5. Не выдумывай меню, кнопки, секции и эффекты, которых нет в тексте.
6. Если данных мало — явно укажи это в "cons", а не додумывай.
7. Каждый пункт — конкретный и проверяемый (без общих фраз вроде «улучшить UX»)."""

USER_PROMPT_TEMPLATE = """Проведи UX-аудит страницы по извлечённому тексту.

URL: __URL__

ТЕКСТ СТРАНИЦЫ:
\"\"\"
__PAGE_TEXT__
\"\"\"

Оцени по всем пунктам (только на основе текста выше):
1) Структура страницы — логика и порядок блоков, сканируемость.
2) Понятность текста — ясность, длина, жаргон, ценность для пользователя.
3) Навигация — ориентиры, разделы, ссылки/пункты (если видны в тексте).
4) Визуальная иерархия — по тексту: заголовки, акценты, приоритет сообщений.
5) CTA и конверсия — призывы к действию, оффер, барьеры к действию.
6) Слабые места и точки роста — что мешает и что даст наибольший эффект.

Верни только JSON вида:
{
  "pros": ["...", "..."],
  "cons": ["...", "..."],
  "recommendations": ["...", "...", "...", "...", "..."]
}

Ограничения:
- "pros": 3–6 пунктов.
- "cons": 3–6 пунктов.
- "recommendations": РОВНО 5 приоритизированных, выполнимых улучшений.
- Пункт = 1–2 предложения, без нумерации внутри строки, без дублей.
- Другие ключи запрещены.
"""

MAX_TEXT_CHARS = 12_000
REQUEST_TIMEOUT = 20
USER_AGENT = (
    "Mozilla/5.0 (compatible; UXReviewer/1.0; +https://example.local/bot)"
)


def _validate_url(url: str) -> str:
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Некорректный URL: {url!r}")
    return cleaned


def fetch_html(url: str) -> str:
    """Загружает HTML страницы по URL."""
    try:
        response = requests.get(
            url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise RuntimeError(f"Таймаут при загрузке URL: {url}") from exc
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "?"
        raise RuntimeError(
            f"HTTP-ошибка {status} при загрузке URL: {url}"
        ) from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Не удалось загрузить URL: {url}") from exc

    response.encoding = response.apparent_encoding or response.encoding
    if not response.text.strip():
        raise RuntimeError(f"Пустой HTML-ответ для URL: {url}")
    return response.text


def extract_text(html: str) -> str:
    """Извлекает чистый текст: без script/style и лишних пробелов."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    if not text:
        raise ValueError("Не удалось извлечь текст со страницы")

    if len(text) > MAX_TEXT_CHARS:
        text = text[:MAX_TEXT_CHARS].rstrip() + "\n\n[...текст обрезан...]"
    return text


def build_prompt(url: str, page_text: str) -> str:
    """Формирует промпт для UX-эксперта без .format() (безопасно для `{` в тексте)."""
    return (
        USER_PROMPT_TEMPLATE
        .replace("__URL__", url)
        .replace("__PAGE_TEXT__", page_text)
    )


def _pick_field(data: dict[str, Any], canonical: str) -> Any:
    """Достаёт поле по каноническому имени или известным алиасам."""
    if canonical in data:
        return data[canonical]

    lowered = {str(key).strip().lower(): value for key, value in data.items()}
    for alias in KEY_ALIASES[canonical]:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    return None


def _coerce_string_list(value: Any, field: str) -> list[str]:
    """Приводит значение к списку непустых строк."""
    if value is None:
        raise ReportValidationError(f"Отсутствует обязательное поле: {field}")

    if isinstance(value, str):
        parts = [
            part.strip(" \t-•*")
            for part in re.split(r"[\n;]+", value)
            if part.strip()
        ]
        if parts:
            return parts
        raise ReportValidationError(
            f"Поле {field} должно быть непустым списком строк"
        )

    if not isinstance(value, list):
        raise ReportValidationError(
            f"Поле {field} должно быть списком, получено: {type(value).__name__}"
        )

    items: list[str] = []
    for item in value:
        if isinstance(item, (dict, list)):
            raise ReportValidationError(
                f"Поле {field} должно содержать только строки"
            )
        text = str(item).strip()
        if text:
            items.append(text)

    if not items:
        raise ReportValidationError(f"Поле {field} не должно быть пустым")
    return items


def validate_report(data: dict[str, Any]) -> UXReport:
    """Валидирует и нормализует ответ LLM к схеме UX-отчёта."""
    if not isinstance(data, dict):
        raise ReportValidationError(
            f"Ожидался JSON-объект, получено: {type(data).__name__}"
        )

    missing = [
        key for key in REQUIRED_KEYS if _pick_field(data, key) is None
    ]
    if missing:
        raise ReportValidationError(
            "В ответе модели нет обязательных ключей: "
            + ", ".join(missing)
        )

    pros = _coerce_string_list(_pick_field(data, "pros"), "pros")
    cons = _coerce_string_list(_pick_field(data, "cons"), "cons")
    recommendations = _coerce_string_list(
        _pick_field(data, "recommendations"), "recommendations"
    )

    if len(recommendations) < 5:
        raise ReportValidationError(
            f"Ожидалось минимум 5 рекомендаций, получено: {len(recommendations)}"
        )

    return {
        "pros": pros,
        "cons": cons,
        "recommendations": recommendations[:5],
    }


def run(url: str) -> UXReport:
    """Точка входа: загрузка страницы → UX-отчёт."""
    validated_url = _validate_url(url)
    html = fetch_html(validated_url)
    page_text = extract_text(html)
    user_prompt = build_prompt(validated_url, page_text)

    try:
        raw_report = ask_llm_json(user_prompt, SYSTEM_PROMPT)
        return validate_report(raw_report)
    except LLMJSONError as exc:
        raise RuntimeError(f"Некорректный JSON от модели: {exc}") from exc
    except ReportValidationError as exc:
        raise RuntimeError(
            f"Ответ модели не прошёл валидацию: {exc}"
        ) from exc
    except (APIError, APIConnectionError, RateLimitError) as exc:
        raise RuntimeError(
            f"Ошибка OpenAI API после повторных попыток: {exc}"
        ) from exc
    except ValueError as exc:
        # Например: нет OPENAI_API_KEY или недопустимая модель
        raise RuntimeError(f"Ошибка конфигурации: {exc}") from exc


if __name__ == "__main__":
    test_url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"

    try:
        report = run(test_url)
    except ValueError as exc:
        print(f"Ошибка валидации: {exc}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as exc:
        print(f"Ошибка выполнения: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001
        print(f"Неожиданная ошибка: {exc}", file=sys.stderr)
        sys.exit(1)

    print(json.dumps(report, ensure_ascii=False, indent=2))
