# SiteLens

**SiteLens** — UX-рецензент сайта. Агент загружает страницу по URL, извлекает текст, отправляет его в LLM и возвращает структурированный UX-отчёт: **плюсы**, **минусы** и **ровно 5 рекомендаций** по улучшению.

Репозиторий: [github.com/ShaykovSergei/SiteLens](https://github.com/ShaykovSergei/SiteLens)

---

## Возможности

- Анализ любой публичной веб-страницы по ссылке
- Точка входа агента: `run(url)`
- Отчёт в формате JSON: `pros` / `cons` / `recommendations`
- Модели: `gpt-4o` (по умолчанию) или `gpt-3.5-turbo`
- Повторы при ошибках OpenAI API — до 3 раз (`tenacity`)
- Веб-интерфейс: ввод URL → отчёт в карточках → **скачивание PDF**
- FastAPI backend: `POST /review`
- Запуск через Docker Compose (dev и production)

---

## Как это работает

```text
URL
 ↓
requests — загрузка HTML
 ↓
BeautifulSoup — очистка текста (без script/style)
 ↓
UX-промпт (system + user)
 ↓
openai_module — запрос к LLM (retries ×3)
 ↓
валидация JSON → { pros, cons, recommendations }
```

---

## Структура проекта

```text
SiteLens/
├── ux_reviewer/              # Агент по ТЗ
│   ├── agent.py              # run(url), парсинг HTML, промпт, валидация
│   ├── openai_module.py      # клиент OpenAI, JSON, retries
│   ├── requirements.txt
│   └── README.md
├── backend/                  # FastAPI-обёртка над агентом
│   ├── main.py               # POST /review → run(url)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                 # React + Vite + Tailwind UI
│   ├── src/
│   ├── Dockerfile            # production (nginx)
│   ├── Dockerfile.dev        # hot-reload
│   └── ...
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Стек

| Слой | Технологии |
|------|------------|
| Агент | Python 3.10+, `openai`, `requests`, `beautifulsoup4`, `python-dotenv`, `tenacity` |
| Backend | FastAPI, Uvicorn, Pydantic |
| Frontend | React 18, Vite, Tailwind CSS, Axios, Framer Motion, jsPDF + html2canvas |
| Инфра | Docker, Docker Compose, nginx (prod UI) |

---

## Требования

- Python ≥ 3.10 (для CLI-агента)
- Node.js 20+ (для локального frontend без Docker) — опционально
- Docker / Docker Compose — для полного стека
- Ключ OpenAI API (или совместимый прокси через `OPENAI_BASE_URL`)

---

## Настройка окружения

1. Скопируйте пример env:

```bash
cp .env.example .env
```

2. Заполните `.env` в **корне** репозитория:

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=
```

| Переменная | Описание |
|------------|----------|
| `OPENAI_API_KEY` | API-ключ (обязательно) |
| `OPENAI_MODEL` | `gpt-4o` или `gpt-3.5-turbo` |
| `OPENAI_BASE_URL` | Опционально: URL совместимого API / прокси (например `https://api.proxyapi.ru/openai/v1`) |

> Файл `.env` не коммитится. В репозитории только `.env.example`.

Для frontend (локально без Docker):

```bash
cp frontend/.env.example frontend/.env
```

```env
VITE_API_URL=http://localhost:8000
```

В Docker dev/prod UI использует `VITE_API_URL=/api`, а Vite/nginx проксируют запросы на сервис `backend:8000`.

---

## Быстрый старт (Docker)

### Режим разработки (hot-reload UI)

```bash
docker compose --profile dev up --build
```

| Сервис | URL |
|--------|-----|
| Frontend (Vite) | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |

Остановка:

```bash
docker compose --profile dev down
```

### Production-сборка UI (nginx)

```bash
docker compose up --build
```

| Сервис | URL |
|--------|-----|
| Frontend | http://localhost:8080 |
| Backend | http://localhost:8000 |

---

## Запуск агента из CLI (без UI)

```bash
cd ux_reviewer
pip install -r requirements.txt
```

Убедитесь, что `.env` лежит в корне `SiteLens/` (или в `ux_reviewer/`).

```bash
python agent.py
python agent.py https://example.com
```

Из кода:

```python
from agent import run

report = run("https://example.com")
print(report["pros"])
print(report["cons"])
print(report["recommendations"])
```

---

## API

### `GET /health`

```json
{ "status": "ok" }
```

### `POST /review`

**Тело запроса:**

```json
{
  "url": "https://example.com"
}
```

**Успешный ответ:**

```json
{
  "pros": [
    "Краткий и понятный текст",
    "..."
  ],
  "cons": [
    "Нет явного CTA",
    "..."
  ],
  "recommendations": [
    "Рекомендация 1",
    "Рекомендация 2",
    "Рекомендация 3",
    "Рекомендация 4",
    "Рекомендация 5"
  ]
}
```

Backend вызывает тот же метод, что и CLI: `ux_reviewer.agent.run(url)`.

Примеры ошибок:

| HTTP | Когда |
|------|--------|
| `400` | Некорректный URL / ошибка валидации входных данных |
| `502` | Сбой загрузки страницы, API LLM или невалидный ответ модели |
| `500` | Неожиданная внутренняя ошибка |

---

## Frontend

Интерфейс SiteLens:

1. Ввод URL страницы
2. Кнопка **«Получить UX-отчёт»**
3. Loader на время анализа
4. Карточки: плюсы / минусы / рекомендации
5. Кнопка **«Скачать PDF»** — сохраняет отчёт в PDF (A4)

Локально (если установлен Node.js):

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Backend при этом должен быть доступен на адресе из `VITE_API_URL`.

---

## Формат UX-отчёта

| Поле | Тип | Описание |
|------|-----|----------|
| `pros` | `string[]` | Сильные стороны (обычно 3–6) |
| `cons` | `string[]` | Слабые места UX (обычно 3–6) |
| `recommendations` | `string[]` | **Ровно 5** приоритизированных улучшений |

Агент оценивает по тексту страницы:

1. Структуру
2. Понятность текста
3. Навигацию
4. Визуальную иерархию (по текстовым сигналам)
5. CTA и конверсию
6. Слабые места и точки роста

---

## Обработка ошибок

- Некорректный URL, таймаут, HTTP-ошибки загрузки HTML → понятное сообщение
- Ошибки OpenAI (`APIError`, `RateLimitError`, `APIConnectionError`) → до **3** повторов с экспоненциальной задержкой
- Ответ модели не JSON / нет нужных ключей → попытка «починить» ответ; при неудаче — контролируемая ошибка
- Во frontend ошибки API показываются отдельным блоком

---

## Переменные для Docker / Vite

| Переменная | Где | Назначение |
|------------|-----|------------|
| `OPENAI_*` | `.env` корня → backend | Ключ, модель, base URL |
| `VITE_API_URL` | frontend | Базовый URL API для браузера |
| `VITE_API_PROXY_TARGET` | frontend-dev | Цель прокси Vite (`http://backend:8000`) |

Схема в Docker:

```text
Браузер → http://localhost:5173/api/... 
       → Vite proxy → http://backend:8000/...
```

---

## Примеры использования

**CLI**

```bash
cd ux_reviewer
python agent.py https://example.com
```

**HTTP**

```bash
curl -X POST http://localhost:8000/review \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.com\"}"
```

**UI**

1. Откройте http://localhost:5173  
2. Вставьте URL  
3. Нажмите **Получить UX-отчёт**  
4. При необходимости — **Скачать PDF**

---

## Разработка

Полезные команды:

```bash
# агент
cd ux_reviewer && python agent.py https://example.com

# backend локально (из venv в корне)
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# полный стек
docker compose --profile dev up --build
```

Рекомендуется не держать параллельно локальный uvicorn и Docker на одном порту `8000`.

---

## Лицензия

Проект учебный / демонстрационный. При необходимости добавьте файл `LICENSE` под вашу модель лицензирования.
