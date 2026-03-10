FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir poetry

COPY pyproject.toml ./
RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi

COPY app ./app
COPY alembic.ini ./alembic.ini
COPY alembic ./alembic

CMD alembic upgrade head && python -m app.seed_admin && uvicorn app.main:app --host 0.0.0.0 --port 8000

