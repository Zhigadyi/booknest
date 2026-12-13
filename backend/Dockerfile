# Backend BookNest. Порядок слоёв: сначала зависимости (меняются редко), потом код — правка кода не пересобирает pip-слой.
FROM python:3.12-slim AS base
ENV PYTHONPATH=/app PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# --- тесты: docker compose --profile test run --rm api-tests (код выхода pytest становится кодом выхода команды)
FROM base AS test
COPY requirements-dev.txt .
RUN pip install -r requirements-dev.txt
COPY . .
CMD ["pytest", "-q"]

# --- рабочий образ (цель по умолчанию — последняя стадия)
FROM base AS runtime
# непривилегированный пользователь: взлом приложения не даёт root внутри контейнера
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin app
COPY alembic.ini .
COPY migrations ./migrations
COPY app ./app
COPY scripts/create_user.py ./scripts/create_user.py
COPY docker-entrypoint.sh .
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
ENTRYPOINT ["sh", "docker-entrypoint.sh"]
