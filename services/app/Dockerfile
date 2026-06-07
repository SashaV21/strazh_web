FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    build-essential \
    tesseract-ocr \
    tesseract-ocr-rus \
    tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

COPY pyproject.toml ./
COPY packages ./packages
COPY services/app ./services/app

RUN pip install --no-cache-dir uv \
    && uv sync --project services/app --no-dev

WORKDIR /workspace/services/app

ENV PYTHONPATH=/workspace/services/app/src

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
