FROM python:3.11-slim

# Piper 1.2.0 needs libgomp and a Linux wheel for piper-phonemize; 3.11 has one.
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 wget ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Fetch the default Piper voice at build time so startup needs no network.
RUN mkdir -p /app/voices && \
    wget -q -O /app/voices/en_US-amy-medium.onnx \
      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx && \
    wget -q -O /app/voices/en_US-amy-medium.onnx.json \
      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json

COPY app.py .

ENV PORT=8080
ENV DEFAULT_VOICE=en_US-amy-medium
ENV VOICE_DIR=/app/voices
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8080}"]
