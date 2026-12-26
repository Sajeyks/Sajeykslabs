# Production image. Coolify builds and runs it through docker-compose.yml.
FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN useradd --create-home --uid 1000 app && chown app:app /app
USER app

# Dependencies first, so code changes don't reinstall them.
COPY --chown=app:app pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Includes db.sqlite3: the site's content ships with the repo. SQLite needs the
# file and its folder writable, hence the ownership.
COPY --chown=app:app . .

# A throwaway key is enough here; the real SECRET_KEY arrives at runtime.
RUN SECRET_KEY=collectstatic-only DEBUG=False python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "2", "--access-logfile", "-"]
