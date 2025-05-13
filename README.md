# visiondesk-api

Публичная **учебная** часть стека, который я использовал в коммерческом desktop+ML проекте (ИП, NDA).

Здесь — только backend-слой: очередь кадров, проверка лицензии по device fingerprint, mock-инференс через отдельный worker.  
Реальный ONNX/YOLO, нативный C++ модуль и продакшен-конфиги **не выкладываю** — это закрытая часть.

Связанный репозиторий с CRUD/API-паттернами: [trackerone](https://github.com/qazqqazq/trackerone).

## Что умеет

- регистрация устройства (`fingerprint` → `X-Device-Token`)
- активация демо-лицензии (ключи из env)
- загрузка кадра → job в Redis → worker возвращает fake detections
- метрики: очередь, средняя latency
- rate limit, request id, `/health`

## Стек

Python 3.12 · FastAPI · SQLAlchemy async · PostgreSQL · Redis · Alembic · Docker

Worker (`worker_mock/`) — отдельный процесс, ходит в internal API. В бою вместо него был бы бинарь с ONNX — здесь намеренно упрощено.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000/docs  
- Postgres: порт `5433`, Redis: `6380` (чтобы не конфликтовать с taskdesk)

## Пример потока

```bash
# 1. устройство
curl -X POST http://localhost:8000/api/v1/devices/register \
  -H "Content-Type: application/json" \
  -d '{"fingerprint":"my-pc-001","label":"home"}'
# сохрани token из ответа

# 2. лицензия (ключ из .env LICENSE_KEYS)
curl -X POST http://localhost:8000/api/v1/licenses/activate \
  -H "X-Device-Token: <token>" \
  -H "Content-Type: application/json" \
  -d '{"license_key":"DEMO-KEY-001"}'

# 3. кадр
curl -X POST http://localhost:8000/api/v1/frames \
  -H "X-Device-Token: <token>" \
  -F "file=@frame.png"

# 4. результат
curl http://localhost:8000/api/v1/frames/1 -H "X-Device-Token: <token>"

# метрики
curl http://localhost:8000/api/v1/metrics
```

## Структура

```
app/           # API, services, repos
worker_mock/   # фейковый inference worker
alembic/
tests/
```

## Закрытая часть (не в репо)

- веса модели и препроцессинг под realtime
- нативный companion-процесс
- продакшен-ключи, HWID-политики, адреса серверов
- GUI клиента

На собеседовании могу нарисовать схему потока данных без цифр и секретов.

## Ограничения (честно)

1. Inference — **заглушка**, не YOLO.
2. Кадры в Redis как hex — для демо; в проде был бы object storage.
3. Internal endpoint защищён только `X-Worker-Key`.
4. Лицензии захардкожены в env, без биллинга.

## Тесты

```bash
pip install -e ".[dev]"
pytest -v
```

## Лицензия

MIT
