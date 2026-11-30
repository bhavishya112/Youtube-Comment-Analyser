FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/data/.cache/huggingface \
    BACKEND_PORT=8001 \
    BACKEND_URL=http://127.0.0.1:8001 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_PORT=10000 \
    PORT=10000

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /app/data/comments /app/data/videos /app/logs /data/.cache/huggingface

COPY space-requirements.txt ./space-requirements.txt
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch \
    && pip install --no-cache-dir -r space-requirements.txt

COPY backend/ ./backend/
COPY pages/ ./pages/
COPY logger.py stopwords.txt ./

EXPOSE 10000
CMD ["bash", "-lc", "set -e; uvicorn backend.orchestrate:app --host 127.0.0.1 --port \"${BACKEND_PORT}\" & backend_pid=$!; trap 'kill \"$backend_pid\" 2>/dev/null || true' EXIT; for attempt in $(seq 1 60); do if ! kill -0 \"$backend_pid\" 2>/dev/null; then wait \"$backend_pid\"; fi; if python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:${BACKEND_PORT}/health', timeout=1)\" >/dev/null 2>&1; then exec streamlit run pages/landingpage.py --server.port=\"${PORT:-10000}\" --server.address=0.0.0.0; fi; sleep 1; done; echo 'FastAPI did not become healthy within 60 seconds' >&2; exit 1"]
