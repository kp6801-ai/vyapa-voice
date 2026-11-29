"""Outside services: Sarvam speech-to-text, Sarvam text-to-speech, Gemini.

Every function returns None (or raises KeyMissing) when its key is not set,
so the app always starts and the screen can say "key not set".
"""
from __future__ import annotations

import base64
import json
import os

import httpx

SARVAM_URL = "https://api.sarvam.ai"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

LANG_CODES = {"hi": "hi-IN", "mr": "mr-IN", "te": "te-IN", "gu": "gu-IN", "en": "en-IN"}


class KeyMissing(Exception):
    pass


def sarvam_key() -> str:
    return os.environ.get("SARVAM_API_KEY", "").strip()


def gemini_key() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def key_status() -> dict:
    return {"sarvam": bool(sarvam_key()), "gemini": bool(gemini_key())}


def transcribe(audio: bytes, filename: str, content_type: str, lang: str | None = None) -> dict:
    """Speech to text with Sarvam Saarika. Language is detected from the audio, unless `lang` is given:
    a one-word answer ("haan") is too short to detect, so answers use the shop's language."""
    key = sarvam_key()
    if not key:
        raise KeyMissing("SARVAM_API_KEY")
    model = os.environ.get("SARVAM_STT_MODEL", "saarika:v2.5")
    with httpx.Client(timeout=30) as client:
        r = client.post(
            f"{SARVAM_URL}/speech-to-text",
            headers={"api-subscription-key": key},
            data={"model": model, "language_code": LANG_CODES.get(lang, "unknown") if lang else "unknown"},
            # Sarvam accepts the bare type only: Chrome sends "audio/webm;codecs=opus"
            files={"file": (filename, audio, (content_type or "audio/webm").split(";")[0].strip())},
        )
    r.raise_for_status()
    body = r.json()
    return {"transcript": body.get("transcript", ""), "language": body.get("language_code")}


# Bulbul v4 conversational voices, one per screen language. SARVAM_SPEAKER overrides all of them.
V4_SPEAKERS = {"hi": "sanchita_hi_assistant", "mr": "ishita_mr_conversational", "te": "pooja_te_conversation",
               "gu": "pooja_gu_conversational", "en": "simran_en_conversation"}


def speak(text: str, lang: str) -> str | None:
    """Text to speech with Sarvam Bulbul. Returns base64 WAV, or None without a key.
    Tries the conversational v4 voice first, then the older v3 voice, then gives up (the browser speaks)."""
    key = sarvam_key()
    if not key or not text:
        return None
    model = os.environ.get("SARVAM_TTS_MODEL") or "bulbul:v4-flash"
    speaker = os.environ.get("SARVAM_SPEAKER") or (V4_SPEAKERS.get(lang, V4_SPEAKERS["hi"]) if "v4" in model else "priya")
    tries = [(model, speaker)] + ([("bulbul:v3", "priya")] if "v4" in model else [])
    for m, sp in tries:
        payload = {"text": text[:480], "target_language_code": LANG_CODES.get(lang, "hi-IN"), "speaker": sp, "model": m}
        try:
            with httpx.Client(timeout=30) as client:
                r = client.post(f"{SARVAM_URL}/text-to-speech",
                                headers={"api-subscription-key": key}, json=payload)
            r.raise_for_status()
            audios = r.json().get("audios") or []
            if audios:
                return audios[0]
        except httpx.HTTPError:
            continue
    return None  # the browser speaks the line instead


GEMINI_PROMPT = """You read what a small shop owner in India said into a voice ledger app.
They may speak Hindi, Marathi, Telugu, Gujarati or English, in any script, mixed freely.
Return ONLY JSON with this shape:
{"type": "sale"|"payment"|"purchase"|"question"|"confirm"|"cancel"|"unknown",
 "customer": name from CUSTOMERS or a new name heard, or null,
 "supplier": name from SUPPLIERS or null,
 "items": [{"name": canonical name from ITEMS, "qty": number}],
 "spoken_total": rupee amount the owner said, or null,
 "mode": "udhaar"|"cash"|"upi"|null,
 "question": {"kind": "today_udhaar"|"today_sales"|"balance"|"stock", "subject": name or item or null} or null,
 "confidence": 0 to 1}
Rules: never invent prices or totals; only report a total the owner actually said.
"udhaar", "baad mein dena", "khate mein" mean credit. "diye", "de gaya", "jama" from a customer is a payment.
Goods arriving from a supplier is a purchase. "haan", "theek hai" alone is confirm; "galat", "cancel" alone is cancel.
If the speech is unclear or empty, type is "unknown" with low confidence.
CUSTOMERS: {customers}
SUPPLIERS: {suppliers}
ITEMS: {items}
OWNER SAID: {text}"""


def gemini_parse(text: str, customers: list[str], suppliers: list[str], items: list[dict]) -> dict:
    key = gemini_key()
    if not key:
        raise KeyMissing("GEMINI_API_KEY")
    model = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
    prompt = (GEMINI_PROMPT
              .replace("{customers}", ", ".join(sorted(set(customers))))
              .replace("{suppliers}", ", ".join(suppliers))
              .replace("{items}", "; ".join(f"{i['name']} ({', '.join(i['aliases'])})" for i in items))
              .replace("{text}", text))
    with httpx.Client(timeout=30) as client:
        r = client.post(
            GEMINI_URL.format(model=model),
            headers={"x-goog-api-key": key},
            json={
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
            },
        )
    r.raise_for_status()
    raw = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    data = json.loads(raw)
    data.setdefault("items", [])
    data.setdefault("confidence", 0.5)
    return data


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()
