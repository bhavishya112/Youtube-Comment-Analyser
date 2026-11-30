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
CMD ["bash", "-lc", "uvicorn backend.orchestrate:app --host 127.0.0.1 --port \"${BACKEND_PORT}\" & exec streamlit run pages/landingpage.py --server.port=\"${PORT:-10000}\" --server.address=0.0.0.0"]
