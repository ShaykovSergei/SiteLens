# SiteLens

SiteLens — UX-рецензент сайта: агент анализирует текст страницы и формирует отчёт с плюсами, минусами и 5 рекомендациями.

## Агент (ТЗ)

```
ux_reviewer/
├── agent.py            # run(url)
├── openai_module.py    # OpenAI + retries ×3
├── requirements.txt
└── README.md
```

```bash
cd ux_reviewer
pip install -r requirements.txt
python agent.py https://example.com
```

## Веб-интерфейс

Frontend + FastAPI вызывают тот же `run(url)` через `POST /review`.

```bash
docker compose --profile dev up --build
```

- UI: http://localhost:5173  
- API: http://localhost:8000/docs  

## Окружение

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=
```
