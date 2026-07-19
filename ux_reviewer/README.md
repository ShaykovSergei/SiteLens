# UX Reviewer

Агент анализирует текст веб-страницы и формирует UX-отчёт: плюсы, минусы и 5 рекомендаций.

## Структура (по ТЗ)

```
ux_reviewer/
├── agent.py
├── openai_module.py
├── requirements.txt
└── README.md
```

## Требования

- Python ≥ 3.10
- Зависимости: `openai`, `requests`, `beautifulsoup4`, `python-dotenv`, `tenacity`
- Модели: `gpt-4o` (по умолчанию) или `gpt-3.5-turbo`

## Установка

```bash
cd ux_reviewer
pip install -r requirements.txt
```

В корне репозитория создайте `.env` (см. `.env.example`):

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=
```

## Запуск

```bash
cd ux_reviewer
python agent.py
python agent.py https://example.com
```

Или из кода:

```python
from agent import run

report = run("https://example.com")
# {"pros": [...], "cons": [...], "recommendations": [5 шт.]}
```

## Формат ответа

```json
{
  "pros": ["...", "..."],
  "cons": ["...", "..."],
  "recommendations": ["...", "...", "...", "...", "..."]
}
```

## Ошибки

- Сбои сети / пустой HTML → понятный `RuntimeError`
- Ошибки OpenAI API → до 3 повторов (`tenacity`)
- Невалидный JSON / схема отчёта → понятная ошибка без необработанного падения
