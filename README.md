# zoe-tts-service

Minimal CPU-only FastAPI + Piper TTS service for DigitalOcean App Platform.

## Files

- `Dockerfile` — Python 3.11 slim, fetches the default voice at build time.
- `app.py` — `/health` (readiness-gated) and `POST /tts` returning WAV.
- `requirements.txt` — pinned FastAPI, Uvicorn, Piper 1.2.0.
- `.do/app.yaml` — one `basic-xxs` service, no database, no secrets.

## Local build

```bash
docker build -t zoe-tts .
docker run --rm -p 8080:8080 zoe-tts
curl -fsS http://localhost:8080/health
curl -fsS -X POST http://localhost:8080/tts \
  -H 'Content-Type: application/json' \
  -d '{"text":"Hello from Zoe."}' --output tts.wav
```

## Deploy

```bash
doctl auth init --context zoe-do
doctl auth switch --context zoe-do
doctl apps create --spec .do/app.yaml --format ID
```

No database is declared. Do not attach one unless the service gains real persistence needs.
