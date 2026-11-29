# Vyapa Voice

A voice ledger for small shops in India. The owner holds one button and says what happened at the counter, in Hindi, Marathi, Telugu, Gujarati or English, mixed however they like. Vyapa shows it back as one card, says it back out loud, and saves it after a single tap.

Built for "India Runs on Voice" (Scaler x Wispr Flow, 2026), theme: Livelihoods and small business.

## Run it

```bash
docker compose up --build
```

Open http://localhost:8000. The app starts without any keys or `.env` file. With no keys you can try every flow by tapping the example lines or typing; the screen shows which keys are not set.

To turn on voice, copy `.env.example` to `.env`, add a Sarvam key (and a Gemini key if you have one), and run the same command again.

## What it does

Say a sale on credit:

> "Ramesh ko do kilo cheeni aur ek tel udhaar, 180 rupaye"

1. Sarvam Saarika turns the speech into text. It detects the language and handles code-mixed speech.
2. The text is read into an intent: customer, items, quantities, payment mode and any total the owner said. Gemini does this when a key is set; a built-in rule reader does it otherwise.
3. Prices and totals always come from the shop's own ledger, never from the model.
4. The screen turns to voice mode and shows one card. Sarvam Bulbul says it back: "सुनीता जी के खाते में 2 किलो चीनी और 1 पैकेट तेल, कुल 180 रुपये उधार। लिख दूँ?"
5. The owner taps Save or says "haan". Stock goes down, the customer's balance goes up, and Undo stays on screen for five seconds.

The same loop handles payments ("Sunita ne 100 diye, UPI se"), supplier deliveries ("Agarwal se 20 kilo cheeni aaya, 800 rupaye, baad mein dena hai") and questions ("aaj kitna udhaar gaya?", "Lakshmi ka kitna baaki hai?", "cheeni kitni bachi?").

## When things go wrong

| Situation | What Vyapa does |
|---|---|
| Noise, silence or unclear speech | Does not guess. Asks the owner to say it again. |
| Two customers with the same name | Shows both with the nickname the owner gave them and asks which one. |
| A name it has never heard | Asks whether to open a new account. |
| Spoken total does not match item prices | Shows both numbers and asks which is right. |
| Payment mode missing | Asks only for that and keeps everything else it heard. |
| Wrong save | "galat hai, cancel" or the Undo button reverses the entry, balance and stock. |
| Mixed languages | Item names match across Hindi, Marathi, Telugu, Gujarati and English (cheeni, sakhar, sugar). Number words in any of these, and digits, are read. |

Nothing is ever saved without the owner's tap or spoken yes.

## Layout

```
app/main.py       HTTP API and static page
app/parser.py     keyless rule reader (romanised and Devanagari input, number words)
app/services.py   Sarvam speech-to-text and text-to-speech, Gemini intent reader
app/logic.py      card building, follow-up questions, save and undo
app/ledger.py     SQLite ledger: customers, items, suppliers, entries
app/i18n.py       labels and spoken lines in five languages
web/              phone-first page: light books, dark voice mode with a live wave
tests/            every flow and failure case above
```

Run the tests with `pip install -r requirements.txt pytest && pytest`.

## Environment

See `.env.example`. Every variable is optional.

| Variable | Used for |
|---|---|
| `SARVAM_API_KEY` | Speech-to-text (Saarika) and spoken readback (Bulbul v3) |
| `GEMINI_API_KEY` | Reading free-form speech into an intent |
| `GEMINI_MODEL` | Defaults to `gemini-flash-lite-latest` |
| `SARVAM_STT_MODEL`, `SARVAM_TTS_MODEL`, `SARVAM_SPEAKER` | Model and voice choice |

Without a Sarvam key the mic falls back to the browser's own speech recognition where the browser has it, and the readback uses the browser's voice.

## Licence

Proprietary. All rights reserved. This is not open source; see `LICENSE`. Viewing is permitted only for judging this hackathon entry.
