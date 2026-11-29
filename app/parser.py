"""Turn what the owner said into an intent.

Two readers produce the same intent shape:
  * rule_parse(): no keys needed. Handles romanised Hindi, Marathi, Telugu and
    Gujarati plus English, digits and Devanagari digits, number words, item
    aliases and payment-mode words.
  * gemini_parse() in llm.py: used when GEMINI_API_KEY is set, for native
    scripts and free-form speech.

The intent never carries money maths. logic.resolve() prices every line from
the ledger, so a model mistake cannot change a balance on its own.

Intent shape:
  {"type": "sale"|"payment"|"purchase"|"question"|"confirm"|"cancel"|"unknown",
   "customer": str|None, "supplier": str|None,
   "items": [{"name": str, "qty": float}], "spoken_total": int|None,
   "mode": "udhaar"|"cash"|"upi"|None,
   "question": {"kind": "today_udhaar"|"today_sales"|"balance"|"stock", "subject": str|None}|None,
   "confidence": float}
"""
from __future__ import annotations

import re
import unicodedata

NUMBER_WORDS = {
    # Hindi / Urdu
    "ek": 1, "do": 2, "teen": 3, "tin": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5,
    "chhe": 6, "che": 6, "chheh": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10, "gyarah": 11,
    "barah": 12, "baarah": 12, "pandrah": 15, "bees": 20, "pachees": 25, "pachchees": 25,
    "tees": 30, "chalis": 40, "chaalis": 40, "pachas": 50, "pachaas": 50, "saath": 60,
    "sattar": 70, "assi": 80, "nabbe": 90, "sau": 100, "hazaar": 1000, "hazar": 1000,
    "dedh": 1.5, "dhai": 2.5, "dhaai": 2.5, "aadha": 0.5, "adha": 0.5, "pav": 0.25, "paav": 0.25,
    # Marathi
    "don": 2, "pach": 5, "saha": 6, "daha": 10, "vees": 20, "pannas": 50, "shambhar": 100,
    "ardha": 0.5, "ardhi": 0.5,
    # Telugu
    "okati": 1, "rendu": 2, "moodu": 3, "mudu": 3, "naalugu": 4, "nalugu": 4, "aidu": 5,
    "padi": 10, "vanda": 100, "iravai": 20, "yabhai": 50,
    # Gujarati
    "be": 2, "tran": 3, "chha": 6,
    # English
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "twenty": 20, "fifty": 50, "hundred": 100, "half": 0.5,
}
MULTIPLIERS = {"sau": 100, "shambhar": 100, "vanda": 100, "hundred": 100, "hazaar": 1000, "hazar": 1000}

DEVANAGARI_WORDS = {
    "एक": "ek", "दो": "do", "तीन": "teen", "चार": "char", "पांच": "paanch", "पाँच": "paanch",
    "दस": "das", "बीस": "bees", "सौ": "sau", "किलो": "kilo", "उधार": "udhaar", "उधर": "udhaar", "नकद": "cash",
    "कैश": "cash", "यूपीआई": "upi", "दिए": "diye", "दिये": "diye", "रुपये": "rupaye", "रुपए": "rupaye",
    "कितना": "kitna", "कितनी": "kitni", "बाकी": "baaki", "आज": "aaj", "हाँ": "haan", "हां": "haan",
    "ठीक": "theek", "है": "hai", "गलत": "galat", "कैंसल": "cancel", "चीनी": "cheeni", "तेल": "tel",
    "चावल": "chawal", "आटा": "atta", "दाल": "dal", "दूध": "doodh", "नमक": "namak", "साबुन": "sabun",
    "पैकेट": "packet", "आया": "aaya", "से": "se", "को": "ko", "ने": "ne", "बचा": "bacha", "बची": "bachi",
    "रमेश": "ramesh", "सुनीता": "sunita", "इमरान": "imran", "लक्ष्मी": "lakshmi", "अनिल": "anil",
    "अग्रवाल": "agarwal", "बाद": "baad", "में": "mein", "देना": "dena",
}


DEVANAGARI_WORDS.update({
    "वाले": "wale", "वाला": "wala", "नया": "naya", "नए": "naye", "घर": "ghar", "करो": "karo", "पहले": "pehle",
    "दूसरे": "doosre", "हाँजी": "haan", "ओके": "ok", "सही": "sahi", "मिला": "mila", "मिले": "mile",
    "छह": "chhe", "छः": "chhe", "सात": "saat", "आठ": "aath", "नौ": "nau", "तीस": "tees", "चालीस": "chalis",
    "पचास": "pachas", "साठ": "saath", "सत्तर": "sattar", "अस्सी": "assi", "नब्बे": "nabbe", "हज़ार": "hazaar",
    "हजार": "hazaar", "डेढ़": "dedh", "ढाई": "dhaai", "आधा": "aadha", "पाव": "paav", "पच्चीस": "pachees",
    "खाते": "khate", "लीटर": "litre", "पीस": "piece", "अंडे": "ande", "अंडा": "anda", "मैगी": "maggi",
    "बिस्कुट": "biscuit", "घी": "ghee", "हल्दी": "haldi", "मिर्च": "mirch", "मिर्ची": "mirchi", "पोहा": "poha",
    "सूजी": "sooji", "बेसन": "besan", "मैदा": "maida", "चाय": "chai", "पत्ती": "patti", "साखर": "sakhar",
    "तांदूळ": "tandul", "पीठ": "pith", "मीठ": "meeth", "दिया": "diya", "दिले": "dile", "आई": "aayi", "आए": "aaye",
    "आला": "aala", "उधारी": "udhari", "रोख": "rokh", "नकद": "cash", "ऑनलाइन": "online", "कैंसिल": "cancel",
    "फ़रीदा": "farida", "फरीदा": "farida", "सुरेश": "suresh", "मीना": "meena", "गोपाल": "gopal", "कविता": "kavita",
    "पटेल": "patel", "रेड्डी": "reddy", "किसको": "kisko", "कितने": "kitne", "बचे": "bache", "का": "ka", "की": "ki", "के": "ke",
    "हाँजी": "haan", "जी": "ji", "नहीं": "nahi", "हिसाब": "hisaab", "दाल": "dal", "दूध": "doodh",
})

MODE_WORDS = {
    "udhaar": "udhaar", "udhar": "udhaar", "udhari": "udhaar", "credit": "udhaar", "khate": "udhaar",
    "khata": "udhaar", "appu": "udhaar", "baaki": None,  # "baaki" alone is a balance question word
    "cash": "cash", "nakad": "cash", "naqad": "cash", "rokda": "cash", "rokh": "cash", "nagadu": "cash",
    "upi": "upi", "gpay": "upi", "phonepe": "upi", "paytm": "upi", "online": "upi",
}
PAY_WORDS = {"diye", "diya", "dile", "dila", "ichadu", "icharu", "aapya", "aapyu", "paid", "jama",
             "chukaya", "bhare", "bharle"}
PURCHASE_WORDS = {"aaya", "aayi", "aaye", "aala", "aali", "vachindi", "vachai", "aavyu", "maal", "delivery"}
QUESTION_WORDS = {"kitna", "kitni", "kitne", "kiti", "kevdha", "entha", "enni", "ketlu", "ketla",
                  "how", "balance", "bacha", "bachi", "bache", "stock", "hisaab", "total"}
CONFIRM_WORDS = {"haan", "ha", "han", "theek", "thik", "ok", "okay", "yes", "ho", "hoy", "avunu", "sare",
                 "barobar", "barabar", "sahi", "confirm"}
CANCEL_WORDS = {"galat", "cancel", "nahi", "nahin", "naka", "vaddu", "wrong", "undo", "hatao", "mita"}
UNIT_WORDS = {"kilo", "kg", "kilogram", "packet", "packets", "paket", "piece", "pieces", "nag",
              "litre", "liter", "ltr", "gram", "dabba", "bottle"}
RUPEE_WORDS = {"rupaye", "rupay", "rupees", "rupee", "rs", "rupaiya", "rupiye", "rupayalu", "rupiya"}
TODAY_WORDS = {"aaj", "aj", "today", "ivala", "eeroju", "aaje"}


def normalise(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text or "")
    # Devanagari digits to ASCII
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    text = text.replace("₹", " rupaye ")
    words = []
    for raw in re.split(r"[\s,.;:!?()\"'।]+", text):
        if not raw:
            continue
        w = DEVANAGARI_WORDS.get(raw, raw).lower()
        # split "2kg" / "180rs"
        m = re.fullmatch(r"(\d+(?:\.\d+)?)([a-z]+)", w)
        if m:
            words.extend([m.group(1), m.group(2)])
        else:
            words.append(w)
    return words


def _num(word: str) -> float | None:
    if re.fullmatch(r"\d+(?:\.\d+)?", word):
        return float(word)
    return NUMBER_WORDS.get(word)


def read_numbers(words: list[str]) -> list[tuple[int, int, float]]:
    """Find numbers, joining spoken compounds like "ek sau assi" -> 180.

    Returns (start_index, end_index_exclusive, value).
    """
    out = []
    i = 0
    while i < len(words):
        v = _num(words[i])
        if v is None:
            i += 1
            continue
        start = i
        total = 0.0
        current = v
        i += 1
        while i < len(words):
            w = words[i]
            if w in MULTIPLIERS:
                current = (current or 1) * MULTIPLIERS[w]
                if MULTIPLIERS[w] >= 1000:
                    total += current
                    current = 0
                i += 1
                continue
            nxt = _num(w)
            if nxt is not None and current >= 100 and nxt < 100 and not re.fullmatch(r"\d+", words[i - 1]):
                current += nxt
                i += 1
                continue
            break
        out.append((start, i, total + current))
    return out


def _match_names(words: list[str], names: list[str]) -> str | None:
    lowered = {n.lower(): n for n in names}
    joined = " ".join(words)
    # longest names first so "patel traders" beats "patel"
    for key in sorted(lowered, key=len, reverse=True):
        if re.search(rf"(?<![a-z]){re.escape(key)}(?![a-z])", joined):
            return lowered[key]
    for key, name in lowered.items():
        first = key.split()[0]
        if first in words:
            return name
    return None


NAME_MARKERS = {"ko", "ne", "la", "ka", "ki", "ke", "ni", "na", "ku", "ki"}


def _new_name(words: list[str], items: list[dict]) -> str | None:
    """A name we have not seen, spoken as "<name> ko ..." or "<name> ne ..."."""
    known = set(NUMBER_WORDS) | set(MODE_WORDS) | PAY_WORDS | PURCHASE_WORDS | QUESTION_WORDS \
        | CONFIRM_WORDS | CANCEL_WORDS | UNIT_WORDS | RUPEE_WORDS | TODAY_WORDS
    known |= {a.lower() for it in items for a in it["aliases"]}
    for i, w in enumerate(words[:-1]):
        if words[i + 1] in NAME_MARKERS and w.isalpha() and w not in known and len(w) > 2:
            return w.title()
    return None


def rule_parse(text: str, customers: list[str], suppliers: list[str], items: list[dict]) -> dict:
    words = normalise(text)
    intent: dict = {"type": "unknown", "customer": None, "supplier": None, "items": [],
                    "spoken_total": None, "mode": None, "question": None, "confidence": 0.0,
                    "words": words}
    if not words:
        return intent
    wset = set(words)

    if wset & CANCEL_WORDS and len(words) <= 4:
        intent.update(type="cancel", confidence=0.9)
        return intent
    if wset & CONFIRM_WORDS and len(words) <= 3:
        intent.update(type="confirm", confidence=0.9)
        return intent

    intent["customer"] = _match_names(words, customers)
    intent["supplier"] = _match_names(words, suppliers)
    if not intent["customer"] and not intent["supplier"]:
        intent["customer"] = _new_name(words, items)
    for w in words:
        if MODE_WORDS.get(w):
            intent["mode"] = MODE_WORDS[w]
    if "baad" in wset and ("dena" in wset or "denge" in wset or "mein" in wset):
        intent["mode"] = "udhaar"

    numbers = read_numbers(words)
    used: set[int] = set()

    # items: alias match, quantity = closest number just before (or just after) the alias
    alias_index = []
    for it in items:
        for alias in it["aliases"]:
            alias_index.append((alias.lower().split(), it["name"]))
    alias_index.sort(key=lambda a: len(a[0]), reverse=True)
    taken: set[int] = set()
    found = []
    for parts, name in alias_index:
        n = len(parts)
        for i in range(len(words) - n + 1):
            if words[i:i + n] == parts and not taken & set(range(i, i + n)):
                taken.update(range(i, i + n))
                found.append((i, name))
    found.sort()
    for pos, name in found:
        if any(f["name"] == name for f in intent["items"]):
            continue
        qty = 1.0
        for k, (s, e, v) in enumerate(numbers):
            if k in used:
                continue
            gap = words[e:pos]
            if e <= pos and all(g in UNIT_WORDS for g in gap) and len(gap) <= 2:
                qty = v
                used.add(k)
                break
        intent["items"].append({"name": name, "qty": qty})

    # spoken total: a number followed by a rupee word, else the last unused number
    leftover = [(k, s, e, v) for k, (s, e, v) in enumerate(numbers) if k not in used]
    for k, s, e, v in leftover:
        if e < len(words) and words[e] in RUPEE_WORDS:
            intent["spoken_total"] = int(round(v))
            used.add(k)
            break
    else:
        if leftover:
            intent["spoken_total"] = int(round(leftover[-1][3]))

    # what kind of entry is it?
    if wset & QUESTION_WORDS:
        q = {"kind": "today_sales", "subject": None}
        if "udhaar" in wset or "udhar" in wset or "baaki" in wset and not intent["customer"]:
            q["kind"] = "today_udhaar"
        if intent["customer"] and (wset & {"baaki", "balance", "kitna", "kitne", "udhaar", "udhar", "hisaab"}):
            q = {"kind": "balance", "subject": intent["customer"]}
        elif intent["items"] and (wset & {"bacha", "bachi", "bache", "stock"}):
            q = {"kind": "stock", "subject": intent["items"][0]["name"]}
        intent.update(type="question", question=q, confidence=0.8)
        return intent

    if wset & PAY_WORDS and intent["customer"] and not intent["items"]:
        intent.update(type="payment", confidence=0.85 if intent["spoken_total"] else 0.5)
        return intent

    if intent["supplier"] and (wset & PURCHASE_WORDS or "se" in wset):
        intent.update(type="purchase", confidence=0.8 if intent["items"] else 0.4)
        return intent

    if intent["items"]:
        intent.update(type="sale", confidence=0.85)
        return intent

    if intent["customer"] and intent["spoken_total"] and intent["mode"] == "udhaar":
        # "Ramesh ko 50 rupaye udhaar" with no items: a plain credit amount
        intent.update(type="sale", confidence=0.7)
        return intent

    intent["confidence"] = 0.2
    return intent
