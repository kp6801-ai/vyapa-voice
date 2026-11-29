"""Vyapa Voice: HTTP API and static page."""
from __future__ import annotations

import os

import httpx
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import logic, services
from .i18n import LANGS, TEXT, item_label, unit_label
from .ledger import Ledger
from .parser import rule_parse

WEB_DIR = os.path.join(os.path.dirname(__file__), "..", "web")

app = FastAPI(title="Vyapa Voice")
ledger = Ledger()


def _lang() -> str:
    return ledger.setting("lang", "hi")


def understand(text: str) -> tuple[dict, str]:
    """Read the owner's words. Gemini when a key is set, the rule reader otherwise."""
    customers = [c["name"] for c in ledger.customers()]
    suppliers = [s["name"] for s in ledger.suppliers()]
    items = ledger.items()
    rules = rule_parse(text, customers, suppliers, items)
    if services.gemini_key():
        try:
            intent = services.gemini_parse(text, customers, suppliers, items)
            intent["words"] = rules["words"]
            # short replies ("haan", "udhaar") are read the same by both; trust the rules there
            if rules["type"] in ("confirm", "cancel") and intent.get("type") not in ("confirm", "cancel"):
                return rules, "rules"
            return intent, "gemini"
        except (httpx.HTTPError, KeyError, ValueError):
            pass
    return rules, "rules"


def with_voice(result: dict) -> dict:
    result["audio"] = services.speak(result.get("say", ""), _lang())
    return result


def handle_text(text: str, pending: dict | None) -> dict:
    lang = _lang()
    intent, reader = understand(text)
    if pending:
        result = logic.answer_by_voice(pending, intent, ledger, lang)
    else:
        result = logic.resolve(intent, ledger, lang)
    result.update(transcript=text, reader=reader)
    return result


class TextTurn(BaseModel):
    text: str
    pending: dict | None = None


class Choice(BaseModel):
    card: dict
    value: str | int


class SaveReq(BaseModel):
    card: dict
    transcript: str = ""


class Settings(BaseModel):
    lang: str | None = None
    shop: str | None = None


@app.get("/")
def index():
    return FileResponse(os.path.join(WEB_DIR, "index.html"))


@app.get("/api/state")
def state():
    lang = _lang()
    return {
        "shop": ledger.setting("shop", "My shop"), "lang": lang, "langs": LANGS, "text": {**TEXT["en"], **TEXT[lang]},
        "keys": services.key_status(), "totals": {**ledger.today_totals(), "to_collect": sum(max(c["balance"], 0) for c in ledger.customers()), "parties_due": sum(1 for c in ledger.customers() if c["balance"] > 0)}, "entries": ledger.today_entries()[:30],
        "customers": ledger.customers(), "items": ledger.items(), "suppliers": ledger.suppliers(),
        "labels": {"items": {i["name"]: item_label(lang, i["name"]) for i in ledger.items()},
                   "units": {u: unit_label(lang, u) for u in ("kg", "packet", "piece")}},
    }


@app.post("/api/settings")
def settings(s: Settings):
    if s.lang in LANGS:
        ledger.set_setting("lang", s.lang)
    if s.shop:
        ledger.set_setting("shop", s.shop[:60])
    return state()


@app.post("/api/turn")
def turn(req: TextTurn):
    """A typed line, or a transcript from the browser's own speech recogniser."""
    return with_voice(handle_text(req.text, req.pending))


@app.post("/api/voice")
async def voice(audio: UploadFile = File(...), pending: str = Form("")):
    import json

    if not services.sarvam_key():
        return JSONResponse({"status": "key_missing", "say": TEXT[_lang()]["key_not_set"] + ": SARVAM_API_KEY",
                             "options": []})
    data = await audio.read()
    if len(data) < 1200:  # under a quarter second of audio
        return with_voice({"status": "retry", "say": TEXT[_lang()]["retry"], "options": [], "transcript": ""})
    try:
        heard = services.transcribe(data, audio.filename or "clip.webm", audio.content_type or "audio/webm",
                                    lang=_lang() if pending else None)
    except httpx.HTTPError:
        return with_voice({"status": "retry", "say": TEXT[_lang()]["retry"], "options": [], "transcript": ""})
    text = (heard.get("transcript") or "").strip()
    if not text:
        return with_voice({"status": "retry", "say": TEXT[_lang()]["retry"], "options": [], "transcript": ""})
    return with_voice(handle_text(text, json.loads(pending) if pending else None))


@app.post("/api/choose")
def choose(req: Choice):
    return with_voice(logic.apply_choice(req.card, req.value, ledger, _lang()))


@app.post("/api/save")
def save(req: SaveReq):
    return with_voice(logic.save(req.card, ledger, _lang(), req.transcript))


@app.post("/api/undo/{entry_id}")
def undo(entry_id: int):
    return with_voice(logic.undo_last(ledger, _lang(), entry_id))


@app.post("/api/reset")
def reset():
    ledger.reset()
    return state()


@app.get("/health")
def health():
    return {"ok": True, "keys": services.key_status()}


app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
