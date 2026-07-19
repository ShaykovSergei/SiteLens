# SiteLens Frontend — UX Reviewer

Интерфейс для агента UX-рецензента: ввод URL → отчёт `pros` / `cons` / `recommendations`.

## Запуск

```bash
cp .env.example .env
npm install
npm run dev
```

```env
VITE_API_URL=http://localhost:8000
```

В Docker: `VITE_API_URL=/api` (прокси на `backend:8000`).

## API

`POST /review` с телом `{ "url": "https://..." }` →

```json
{
  "pros": ["..."],
  "cons": ["..."],
  "recommendations": ["...", "...", "...", "...", "..."]
}
```

Backend вызывает `ux_reviewer.agent.run(url)`.
