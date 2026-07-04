FROM python:3.12-slim

WORKDIR /app

COPY shared/pyproject.toml shared/pyproject.toml
COPY shared/shared shared/shared
COPY backend/pyproject.toml backend/pyproject.toml
COPY backend/app backend/app
COPY backend/alembic backend/alembic
COPY backend/alembic.ini backend/alembic.ini

RUN pip install --no-cache-dir -e ./shared -e ./backend

WORKDIR /app/backend

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
