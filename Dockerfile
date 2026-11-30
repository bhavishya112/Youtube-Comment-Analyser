FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/data/.cache/huggingface \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_PORT=7860 \
    PORT=7860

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
COPY streamlit_app.py ./
COPY logger.py stopwords.txt ./

EXPOSE 7860
CMD ["bash", "-lc", "exec streamlit run streamlit_app.py --server.port=\"${PORT:-7860}\" --server.address=0.0.0.0"]
