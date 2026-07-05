# 02_student_task — версия для студентов

Эта папка — почти рабочая копия `01_demo_base`, но с **TODO**-блоками и
заготовками расширений. Базовый сервис запускается и работает (rule-based
классификация + fallback). Ваша задача — подключить LLM и реализовать
2–3 расширения.

---

## 0. Запуск (как в демо)

```bash
cd 02_student_task
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload      # Terminal 1 — backend
streamlit run ui.py                # Terminal 2 — UI
```

- **Streamlit UI**: http://localhost:8501
- **Swagger UI**: http://localhost:8000/docs

> UI запрашивает бэкенд на `http://localhost:8000`. Если он на другом адресе:
> `API_URL=http://host:port streamlit run ui.py`.

По умолчанию `LLM_ENABLED=false` → работает только rule-based классификация.

---

## Минимальные задачи (обязательно)

### 1. Подключить Alem Plus LLM (Gemma4)

- В `.env` вписать `ALEMPLUS_API_KEY` (из карточки Gemma4 на AlemCloud).
- `LLM_ENABLED=true`.
- Проверить, что `POST /triage` возвращает `"source": "llm"`.

> См. TODO в `app/llm_client.py`.

### 2. Улучшить fallback / routing

- Добавить свои keyword-правила в `app/fallback.py` (RULES, CAUSE_ACTIONS).
- Проверить, что без LLM сервис всё равно что-то разумное возвращает.

### 3. Добавить одно расширение из списка ниже

Реализовать минимум **одно** расширение (рекомендуется 2–3).

---

## Расширения (выбрать 1–3)

Все заготовки лежат в `extensions/`. Каждое расширение содержит TODO-контракт
и подсказки по интеграции.

| # | Расширение | Файл | Эндпоинт/хук |
|---|-----------|------|--------------|
| 1 | **Redis Cache** | `extensions/redis_cache.py` | хук в `app/triage.py`, поле `cached` в response |
| 2 | **Langfuse Tracing** | `extensions/langfuse_tracing.py` | обернуть вызов LLM |
| 3 | **PostgreSQL Mode** | (docker-compose в корне) | `DATABASE_URL`, `alembic upgrade head` |
| 4 | **Score API** | `extensions/score_api.py` | поля `score`, `score_reason` |
| 5 | **OCR Incident Creator** | `extensions/ocr_tool.py` | `POST /triage-from-image` |
| 6 | **Speech-to-text Ticket** | `extensions/speech_to_text_tool.py` | `POST /triage-from-audio` |
| 7 | **MinIO Storage** | (новая миграция) | поле `attachment_url` |
| 8 | **`/metrics` Endpoint** | `app/crud.py`, `app/main.py` | `GET /metrics` |
| 9 | **Human Review Queue** | `app/models.py`, `app/main.py` | `GET /review-queue` |
| 10 | **n8n / Low-code Flow** | (внешний) | webhook → `POST /triage` |

### Как искать TODO в коде

```bash
grep -rn "TODO(student)" .
```

---

## Критерии готовности (студент)

```text
- запустил сервис
- реализовал минимум 2 расширения (минимум: LLM + 1 расширение)
- показал demo через Swagger
- объяснил архитектуру
- объяснил fallback
- объяснил, где могут быть failures
```

---

## Финальное объяснение (1 минута)

В конце будьте готовы ответить:

1. Какие компоненты есть в системе?
2. Как работает request flow?
3. Где может сломаться pipeline?
4. Что происходит, если LLM недоступна?
5. Что сохраняется в БД?
6. Какое расширение вы добавили?
7. Как это связано с production AI system?
