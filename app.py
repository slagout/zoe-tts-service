"""Minimal Piper TTS service: POST /tts -> audio/wav, GET /health."""

from __future__ import annotations

import io
import os
import wave
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from piper import PiperVoice

VOICE_DIR = Path(os.environ.get("VOICE_DIR", "voices"))
DEFAULT_VOICE = os.environ.get("DEFAULT_VOICE", "en_US-amy-medium")
MAX_TEXT_CHARS = 5_000

_voices: dict[str, PiperVoice] = {}


def _load(voice: str) -> PiperVoice:
    if voice not in _voices:
        onnx = VOICE_DIR / f"{voice}.onnx"
        if not onnx.exists():
            raise RuntimeError(f"unknown voice: {voice}")
        _voices[voice] = PiperVoice.load(str(onnx))
    return _voices[voice]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Health only passes once the default voice is actually loaded.
    _load(DEFAULT_VOICE)
    yield


app = FastAPI(title="Zoe TTS", lifespan=lifespan)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "zoe-tts", "health": "/health", "tts": "POST /tts"}


@app.get("/favicon.ico")
def favicon() -> Response:
    return Response(status_code=204)


class TTSRequest(BaseModel):
    text: str
    voice: str = DEFAULT_VOICE


@app.get("/health")
def health() -> dict[str, object]:
    return {
        "ok": DEFAULT_VOICE in _voices,
        "default_voice": DEFAULT_VOICE,
    }


@app.post("/tts")
def tts(req: TTSRequest) -> StreamingResponse:
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="text is required")
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(status_code=422, detail=f"text too long ({MAX_TEXT_CHARS} char max)")

    try:
        voice = _load(req.voice)
    except RuntimeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        voice.synthesize(text, wav)

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="audio/wav",
        headers={"Content-Disposition": "inline; filename=tts.wav"},
    )
