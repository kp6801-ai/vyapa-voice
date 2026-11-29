"""From intent to card, follow-up question, answer, or save.

The app asks one question at a time and never saves without the owner's
tap or spoken yes. Prices and totals always come from the ledger.
"""
from __future__ import annotations

from .i18n import MODE_SPOKEN, SPOKEN, item_label, join_items, qty_text, spoken_name, t, unit_label
from .ledger import Ledger

CONFIDENCE_FLOOR = 0.45


def _price_lines(ledger: Ledger, intent_items: list[dict]) -> tuple[list[dict], list[str]]:
    by_name = {i["name"]: i for i in ledger.items()}
    alias = {a.lower(): i for i in by_name.values() for a in i["aliases"]}
    lines, unknown = [], []
    for it in intent_items:
        name = str(it.get("name", "")).lower().strip()
        item = by_name.get(name) or alias.get(name)
        if not item:
            unknown.append(name)
            continue
        qty = float(it.get("qty") or 1)
        lines.append({"item_id": item["id"], "name": item["name"], "qty": qty, "unit": item["unit"],
                      "price": item["price"], "amount": int(round(qty * item["price"]))})
    return lines, unknown


def build_card(intent: dict, ledger: Ledger) -> dict:
    kind = intent["type"]
    card = {"type": kind, "party_id": None, "party_name": None, "party_nick": "", "items": [],
            "computed_total": 0, "spoken_total": intent.get("spoken_total"), "total": 0,
            "mode": intent.get("mode"), "needs": [], "options": {}, "heard_name": None}

    if kind in ("sale", "purchase"):
        card["items"], _ = _price_lines(ledger, intent.get("items") or [])
        card["computed_total"] = sum(ln["amount"] for ln in card["items"])

    if kind in ("sale", "payment"):
        name = intent.get("customer")
        card["heard_name"] = name
        if name:
            matches = [c for c in ledger.customers() if c["name"].lower() == name.lower()]
            if len(matches) == 1:
                card["party_id"], card["party_name"] = matches[0]["id"], matches[0]["name"]
                card["party_nick"] = matches[0]["nickname"]
            elif len(matches) > 1:
                card["party_name"] = matches[0]["name"]
                card["needs"].append("customer_pick")
                card["options"]["customer_pick"] = [
                    {"value": c["id"], "label": f"{c['name']}, {c['nickname']}" if c["nickname"] else c["name"]}
                    for c in matches]
            else:
                card["party_name"] = name.title()
                card["needs"].append("new_customer")
        elif kind == "payment" or card["mode"] == "udhaar":
            card["needs"].append("customer")

    if kind == "purchase":
        name = intent.get("supplier")
        match = next((s for s in ledger.suppliers() if name and s["name"].lower() == name.lower()), None)
        if match:
            card["party_id"], card["party_name"] = match["id"], match["name"]

    # totals
    if kind == "payment":
        card["total"] = int(card["spoken_total"] or 0)
        card["mode"] = card["mode"] if card["mode"] in ("cash", "upi") else (card["mode"] and "cash")
        if not card["total"]:
            card["needs"].append("amount")
    else:
        spoken, calc = card["spoken_total"], card["computed_total"]
        if card["items"] and spoken and spoken != calc:
            card["needs"].append("total")
            card["options"]["total"] = [{"value": spoken, "label": str(spoken)},
                                        {"value": calc, "label": str(calc)}]
            card["total"] = calc
        else:
            card["total"] = calc or int(spoken or 0)

    if kind in ("sale", "purchase", "payment") and not card["mode"]:
        card["needs"].append("mode")
    return card


def _question_for(card: dict, lang: str) -> tuple[str, list[dict]]:
    need = card["needs"][0]
    if need == "customer_pick":
        return t(lang, "pick_customer", name=spoken_name(lang, card["party_name"])), card["options"]["customer_pick"]
    if need == "new_customer":
        return t(lang, "new_customer", name=card["party_name"]), [
            {"value": "yes", "label": "✓"}, {"value": "no", "label": "✕"}]
    if need == "total":
        return t(lang, "mismatch", said=card["spoken_total"], calc=card["computed_total"]), card["options"]["total"]
    if need == "mode":
        modes = ["udhaar", "cash", "upi"] if card["type"] != "payment" else ["cash", "upi"]
        return t(lang, "ask_mode"), [{"value": m, "label": t(lang, m)} for m in modes]
    if need == "customer":
        return t(lang, "ask_customer"), []
    if need == "amount":
        return t(lang, "retry"), []
    return t(lang, "retry"), []


def readback(card: dict, lang: str) -> str:
    """What the app says back before saving, phrased like a helper at the counter."""
    lines = SPOKEN.get(lang, SPOKEN["hi"])
    modes = MODE_SPOKEN.get(lang, MODE_SPOKEN["hi"])
    name = spoken_name(lang, card.get("party_name"))
    items = join_items(lang, [f"{qty_text(ln['qty'])} {unit_label(lang, ln['unit'])} {item_label(lang, ln['name'])}"
                              for ln in card["items"]])
    mode = modes.get(card.get("mode") or "cash", "")
    if card["type"] == "payment":
        return lines["payment"].format(name=name, total=card["total"], mode=mode)
    if card["type"] == "purchase":
        later = lines["later"] if card.get("mode") == "udhaar" else ""
        return lines["purchase"].format(name=name, items=items, total=card["total"], later=later)
    if name and card.get("mode") == "udhaar":
        return lines["sale_credit"].format(name=name, items=items, total=card["total"], mode=mode)
    lead = f"{name}, " if name else ""
    return lines["sale"].format(name=lead, items=items, total=card["total"], mode=mode)


def answer_question(q: dict, ledger: Ledger, lang: str) -> str:
    kind = (q or {}).get("kind")
    subject = (q or {}).get("subject")
    if kind == "today_udhaar":
        return t(lang, "today_udhaar", amount=ledger.today_totals()["udhaar"])
    if kind == "balance" and subject:
        matches = [c for c in ledger.customers() if c["name"].lower() == str(subject).lower()]
        if matches:
            if len(matches) > 1:
                return " ".join(t(lang, "balance", name=f"{spoken_name(lang, c['name'])} ({c['nickname']})", amount=c["balance"])
                                for c in matches)
            return t(lang, "balance", name=spoken_name(lang, matches[0]["name"]), amount=matches[0]["balance"])
    if kind == "stock" and subject:
        item = next((i for i in ledger.items() if i["name"] == subject), None)
        if item:
            return t(lang, "stock", item=item_label(lang, item["name"]), qty=qty_text(item["stock"]),
                     unit=unit_label(lang, item["unit"]))
    return t(lang, "today_sales", amount=ledger.today_totals()["sales"])


def respond(card: dict, lang: str) -> dict:
    if card["needs"]:
        question, options = _question_for(card, lang)
        return {"status": "ask", "card": card, "say": question, "options": options}
    return {"status": "card", "card": card, "say": readback(card, lang), "options": []}


def resolve(intent: dict, ledger: Ledger, lang: str) -> dict:
    """A fresh utterance with nothing pending."""
    kind = intent.get("type")
    if kind == "question":
        return {"status": "answer", "card": None, "say": answer_question(intent.get("question"), ledger, lang),
                "options": []}
    if kind == "cancel":
        return undo_last(ledger, lang)
    if kind not in ("sale", "payment", "purchase") or float(intent.get("confidence") or 0) < CONFIDENCE_FLOOR:
        return {"status": "retry", "card": None, "say": t(lang, "retry"), "options": []}
    card = build_card(intent, ledger)
    if kind in ("sale", "purchase") and not card["items"] and not card["total"]:
        return {"status": "retry", "card": None, "say": t(lang, "retry"), "options": []}
    return respond(card, lang)


def apply_choice(card: dict, value, ledger: Ledger, lang: str) -> dict:
    """The owner tapped an option or answered the open question by voice."""
    need = card["needs"][0] if card["needs"] else None
    if need == "customer_pick":
        chosen = next((o for o in card["options"]["customer_pick"] if str(o["value"]) == str(value)), None)
        if chosen:
            c = ledger.customer(int(chosen["value"]))
            card.update(party_id=c["id"], party_name=c["name"], party_nick=c["nickname"])
            card["needs"].pop(0)
    elif need == "new_customer":
        if value == "yes":
            card["party_id"] = ledger.add_customer(card["party_name"])
            card["needs"].pop(0)
        else:
            return {"status": "cancelled", "card": None, "say": t(lang, "undone"), "options": []}
    elif need == "total":
        try:
            v = int(value)
        except (TypeError, ValueError):
            v = None
        if v in (card["spoken_total"], card["computed_total"]):
            card["total"] = v
            card["needs"].pop(0)
    elif need == "mode" and value in ("udhaar", "cash", "upi"):
        card["mode"] = value
        card["needs"].pop(0)
    elif need == "amount":
        try:
            card["total"] = int(value)
            card["needs"].pop(0)
        except (TypeError, ValueError):
            pass
    return respond(card, lang)


def answer_by_voice(card: dict, intent: dict, ledger: Ledger, lang: str) -> dict:
    """Map a spoken reply onto the open question, e.g. "udhaar" or "doodh wale"."""
    need = card["needs"][0] if card["needs"] else None
    words = intent.get("words") or []
    joined = " ".join(words)
    if intent.get("type") == "cancel":
        return {"status": "cancelled", "card": None, "say": t(lang, "undone"), "options": []}
    if need is None:
        if intent.get("type") == "confirm":
            return save(card, ledger, lang)
        return resolve(intent, ledger, lang)
    if need == "mode" and intent.get("mode"):
        return apply_choice(card, intent["mode"], ledger, lang)
    if need == "customer_pick":
        for o in card["options"]["customer_pick"]:
            nick = o["label"].split(",", 1)[-1].strip().lower()
            if nick and nick in joined:
                return apply_choice(card, o["value"], ledger, lang)
        for word, idx in (("pehle", 0), ("pehla", 0), ("first", 0), ("doosre", 1), ("dusre", 1), ("second", 1)):
            if word in words and idx < len(card["options"]["customer_pick"]):
                return apply_choice(card, card["options"]["customer_pick"][idx]["value"], ledger, lang)
    if need == "new_customer":
        if intent.get("type") == "confirm":
            return apply_choice(card, "yes", ledger, lang)
    if need in ("total", "amount") and intent.get("spoken_total"):
        return apply_choice(card, intent["spoken_total"], ledger, lang)
    if need == "customer" and intent.get("customer"):
        card["needs"].pop(0)
        intent2 = {"type": card["type"], "customer": intent["customer"], "items": [
            {"name": ln["name"], "qty": ln["qty"]} for ln in card["items"]],
            "spoken_total": card["spoken_total"], "mode": card["mode"], "confidence": 1}
        return respond(build_card(intent2, ledger), lang)
    return respond(card, lang)


def save(card: dict, ledger: Ledger, lang: str, transcript: str = "") -> dict:
    if card.get("needs"):
        return respond(card, lang)
    entry_id = ledger.apply_entry(card, transcript)
    return {"status": "saved", "card": card, "entry_id": entry_id, "say": t(lang, "saved"), "options": []}


def undo_last(ledger: Ledger, lang: str, entry_id: int | None = None) -> dict:
    entry_id = entry_id or ledger.last_entry_id()
    if entry_id and ledger.undo(entry_id):
        return {"status": "undone", "card": None, "entry_id": entry_id, "say": t(lang, "undone"), "options": []}
    return {"status": "answer", "card": None, "say": t(lang, "nothing_to_undo"), "options": []}
