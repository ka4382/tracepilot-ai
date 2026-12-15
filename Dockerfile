FROM node:22-bookworm-slim AS console
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/app app
COPY frontend/next.config.mjs frontend/tsconfig.json ./
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY backend backend
COPY data data
COPY mcp_server mcp_server
COPY simulator/__init__.py simulator/checks.py simulator/
COPY benchmarks/results/summary.json benchmarks/results/summary.json
COPY alembic.ini .
COPY migrations migrations
COPY --from=console /ui/out frontend/out
RUN useradd --create-home tracepilot && mkdir -p .runtime && chown tracepilot .runtime
USER tracepilot
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000"]
