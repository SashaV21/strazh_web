#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

MODEL="${OLLAMA_MODEL:-qwen2.5:3b-instruct-q4_K_M}"
COMPOSE="${COMPOSE:-docker compose}"

if curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "==> Ollama already running on host"
  export OLLAMA_HOST=host.docker.internal
  $COMPOSE up -d --build --wait
else
  echo "==> Starting Docker stack with Ollama container (profile: with-ollama)"
  $COMPOSE --profile with-ollama up -d --build --wait || {
    echo "Failed. If 'no space left on device', free disk or run: ollama serve"
    echo "  OLLAMA_HOST=host.docker.internal $COMPOSE up -d --build"
    exit 1
  }
fi

echo "==> Ollama: ensure model is present"
if curl -sf "http://127.0.0.1:11434/api/tags" | grep -q "$MODEL"; then
  echo "Model $MODEL already loaded."
else
  echo "Model not found in tags; run: $COMPOSE run --rm ollama-pull"
fi

echo "==> Warm up model in memory"
curl -s "http://127.0.0.1:11434/api/generate" \
  -d "{\"model\":\"$MODEL\",\"prompt\":\"test\",\"keep_alive\":-1}" >/dev/null || true

echo "==> Health checks"
curl -sf http://127.0.0.1:8000/health
curl -sf http://127.0.0.1:8001/health
curl -sf -o /dev/null -w "frontend HTTP %{http_code}\n" http://127.0.0.1:5173/

echo "==> API login smoke test"
curl -sf -X POST http://127.0.0.1:8000/api/strazh/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin12345"}' >/dev/null

if command -v uv >/dev/null 2>&1; then
  echo "==> Preloading demo examples (optional cache warm-up)"
  uv run python scripts/preload_demo_examples.py || echo "Preload skipped (non-fatal)."
fi

echo ""
echo "Ready:"
echo "  Frontend  http://127.0.0.1:5173"
echo "  API       http://127.0.0.1:8000/docs"
echo "  RAG       http://127.0.0.1:8001/health"
echo "  Ollama    http://127.0.0.1:11434"
