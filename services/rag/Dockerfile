FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

COPY pyproject.toml ./
COPY packages ./packages
COPY services/rag ./services/rag

RUN pip install --no-cache-dir uv \
    && uv sync --project services/rag --no-dev

WORKDIR /workspace/services/rag

ENV PYTHONPATH=/workspace/services/rag/src

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "rag.main:app", "--host", "0.0.0.0", "--port", "8000"]
