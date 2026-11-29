"""Every flow and failure case from the Round 1 prompt, run with no keys."""
import os

import pytest

os.environ["VYAPA_DB"] = ":memory:"
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("SARVAM_API_KEY", None)

from app import logic  # noqa: E402
from app.ledger import Ledger  # noqa: E402
from app.parser import read_numbers, normalise, rule_parse  # noqa: E402


@pytest.fixture
def led():
    return Ledger(":memory:")


def parse(led, text):
    return rule_parse(text, [c["name"] for c in led.customers()], [s["name"] for s in led.suppliers()], led.items())


def turn(led, text, pending=None, lang="hi"):
    intent = parse(led, text)
    if pending:
        return logic.answer_by_voice(pending, intent, led, lang)
    return logic.resolve(intent, led, lang)


def test_spoken_numbers():
    assert read_numbers(normalise("ek sau assi"))[0][2] == 180
    assert read_numbers(normalise("do kilo"))[0][2] == 2
    assert read_numbers(normalise("₹ १८०"))[0][2] == 180
    assert read_numbers(normalise("dedh kilo"))[0][2] == 1.5


def test_credit_sale_flow(led):
    # Sunita is a unique name, so the card comes straight back
    r = turn(led, "Sunita ko do kilo cheeni aur ek tel udhaar, 180 rupaye")
    assert r["status"] == "card"
    card = r["card"]
    assert [(ln["name"], ln["qty"]) for ln in card["items"]] == [("cheeni", 2), ("tel", 1)]
    assert card["total"] == 180 and card["mode"] == "udhaar"
    before = led.customer(card["party_id"])["balance"]
    stock_before = {i["name"]: i["stock"] for i in led.items()}
    saved = turn(led, "haan", pending=card)
    assert saved["status"] == "saved"
    assert led.customer(card["party_id"])["balance"] == before + 180
    stock_after = {i["name"]: i["stock"] for i in led.items()}
    assert stock_after["cheeni"] == stock_before["cheeni"] - 2


def test_two_customers_same_name(led):
    r = turn(led, "Ramesh ko do kilo cheeni aur ek tel udhaar, 180 rupaye")
    assert r["status"] == "ask" and r["card"]["needs"][0] == "customer_pick"
    assert len(r["options"]) == 2
    r2 = turn(led, "doodh wale", pending=r["card"])
    assert r2["status"] == "card" and r2["card"]["party_nick"] == "doodh wale"


def test_unknown_customer(led):
    r = turn(led, "Kavita ko ek doodh udhaar")
    assert r["status"] == "ask" and r["card"]["needs"][0] == "new_customer"
    r2 = turn(led, "haan", pending=r["card"])
    assert r2["status"] == "card"
    assert any(c["name"] == "Kavita" for c in led.customers())


def test_total_mismatch(led):
    r = turn(led, "Sunita ko do kilo cheeni aur ek tel udhaar 205 rupaye")
    assert r["status"] == "ask" and r["card"]["needs"][0] == "total"
    assert "205" in r["say"] and "180" in r["say"]
    r2 = logic.apply_choice(r["card"], 180, led, "hi")
    assert r2["status"] == "card" and r2["card"]["total"] == 180


def test_missing_mode_asks_only_that(led):
    r = turn(led, "Sunita ko do kilo chawal")
    assert r["status"] == "ask" and r["card"]["needs"] == ["mode"]
    r2 = turn(led, "udhaar", pending=r["card"])
    assert r2["status"] == "card"
    assert r2["card"]["items"][0]["name"] == "chawal" and r2["card"]["mode"] == "udhaar"


def test_payment(led):
    r = turn(led, "Sunita ne 100 diye, UPI se")
    assert r["status"] == "card"
    assert r["card"]["type"] == "payment" and r["card"]["total"] == 100 and r["card"]["mode"] == "upi"
    before = led.customer(r["card"]["party_id"])["balance"]
    logic.save(r["card"], led, "hi")
    assert led.customer(r["card"]["party_id"])["balance"] == before - 100


def test_supplier_delivery(led):
    r = turn(led, "Agarwal se 20 kilo cheeni aaya, 800 rupaye, baad mein dena hai")
    assert r["status"] == "card", r
    card = r["card"]
    assert card["type"] == "purchase" and card["mode"] == "udhaar" and card["total"] == 800
    stock = next(i for i in led.items() if i["name"] == "cheeni")["stock"]
    logic.save(card, led, "hi")
    assert next(i for i in led.items() if i["name"] == "cheeni")["stock"] == stock + 20
    assert next(s for s in led.suppliers() if s["name"] == "Agarwal")["payable"] == 800


def test_questions(led):
    r = turn(led, "Sunita ko ek tel udhaar")
    logic.save(r["card"], led, "hi")
    assert "100" in turn(led, "aaj kitna udhaar gaya?")["say"]
    assert "440" in turn(led, "Sunita ka kitna baaki hai?")["say"]
    assert turn(led, "cheeni kitni bachi?")["status"] == "answer"


def test_noise_is_not_guessed(led):
    assert turn(led, "")["status"] == "retry"
    assert turn(led, "haan ji woh kya tha")["status"] == "retry"


def test_cancel_reverses_last_save(led):
    r = turn(led, "Sunita ko ek tel udhaar")
    s = logic.save(r["card"], led, "hi")
    bal = led.customer(r["card"]["party_id"])["balance"]
    u = turn(led, "galat hai, cancel")
    assert u["status"] == "undone" and u["entry_id"] == s["entry_id"]
    assert led.customer(r["card"]["party_id"])["balance"] == bal - 100


def test_mixed_language_aliases(led):
    # Marathi sakhar, Telugu nune, English digits and kg
    r = turn(led, "Sunita la 2kg sakhar ani ek nune packet udhaar")
    assert r["status"] == "card"
    assert {ln["name"] for ln in r["card"]["items"]} == {"cheeni", "tel"}


def test_nothing_saved_without_confirm(led):
    r = turn(led, "Sunita ko ek tel udhaar")
    assert r["status"] == "card"
    assert led.today_entries() == []


def test_readback_languages(led):
    r = turn(led, "Sunita ko ek tel udhaar")
    for lang in ("hi", "mr", "te", "gu", "en"):
        text = logic.readback(r["card"], lang)
        assert "100" in text


def test_devanagari_transcript_from_sarvam(led):
    # what Saarika returns for spoken Hindi: native script, numbers as words
    r = turn(led, "सुनीता जी के खाते में दो किलो चीनी और एक पैकेट तेल कुल एक सौ अस्सी रुपये उधार")
    assert r["status"] == "card"
    assert r["card"]["total"] == 180 and r["card"]["mode"] == "udhaar"
    assert "लिख दूँ" in r["say"]
