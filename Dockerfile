FROM python:3.12-slim
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY aegisot ./aegisot
COPY dashboard ./dashboard
COPY configs ./configs
COPY reports ./reports
RUN useradd --create-home analyst
USER analyst
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
CMD ["python","-m","uvicorn","aegisot.api:app","--host","0.0.0.0","--port","8000"]
