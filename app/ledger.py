"""SQLite ledger for one shop: customers, items, suppliers and entries.

Every change to a balance or stock goes through apply_entry() so that undo
can reverse it exactly.
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager

DB_PATH = os.environ.get("VYAPA_DB", os.path.join(os.path.dirname(__file__), "..", "data", "vyapa.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    nickname TEXT DEFAULT '',
    balance INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    payable INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    aliases TEXT NOT NULL DEFAULT '[]',
    unit TEXT NOT NULL,
    price INTEGER NOT NULL,
    stock REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY,
    ts REAL NOT NULL,
    kind TEXT NOT NULL,
    party_id INTEGER,
    party_name TEXT,
    mode TEXT,
    total INTEGER NOT NULL DEFAULT 0,
    lines TEXT NOT NULL DEFAULT '[]',
    transcript TEXT DEFAULT '',
    undone INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

SEED_CUSTOMERS = [
    ("Ramesh", "doodh wale", 120), ("Ramesh", "naya ghar", 0), ("Sunita", "", 340),
    ("Imran", "", 0), ("Lakshmi", "", 560), ("Anil", "", 90), ("Farida", "", 0),
    ("Suresh", "", 210), ("Meena", "", 0), ("Gopal", "", 75),
]
SEED_SUPPLIERS = [("Agarwal", 0), ("Patel Traders", 1500), ("Reddy Agencies", 0)]
# name, aliases (Hindi / Marathi / Telugu / Gujarati / English), unit, price in rupees, stock
SEED_ITEMS = [
    ("cheeni", ["cheeni", "chini", "shakkar", "sakhar", "sugar", "chakkera", "khand"], "kg", 40, 50),
    ("tel", ["tel", "oil", "tela", "nune", "tel packet"], "packet", 100, 30),
    ("chawal", ["chawal", "chaawal", "tandul", "rice", "biyyam", "chokha"], "kg", 60, 80),
    ("atta", ["atta", "aata", "pith", "wheat flour", "godhuma pindi", "lot"], "kg", 45, 60),
    ("dal", ["dal", "daal", "toor dal", "pappu", "tur dal"], "kg", 140, 25),
    ("doodh", ["doodh", "dudh", "milk", "paalu"], "packet", 30, 40),
    ("chai patti", ["chai patti", "chai", "tea", "chaha", "tea powder"], "packet", 120, 20),
    ("namak", ["namak", "meeth", "salt", "uppu", "mithu"], "packet", 25, 40),
    ("sabun", ["sabun", "saban", "soap", "sabbu"], "piece", 35, 60),
    ("biscuit", ["biscuit", "biskut", "parle", "parle g"], "packet", 10, 120),
    ("maida", ["maida", "menda"], "kg", 40, 30),
    ("besan", ["besan", "senaga pindi", "chana atta"], "kg", 90, 20),
    ("anda", ["anda", "ande", "egg", "eggs", "guddu", "andi"], "piece", 7, 150),
    ("ghee", ["ghee", "tup", "neyyi"], "packet", 280, 10),
    ("haldi", ["haldi", "halad", "turmeric", "pasupu"], "packet", 30, 25),
    ("mirchi", ["mirchi", "mirch", "lal mirch", "chilli", "karam", "tikhat"], "packet", 40, 25),
    ("poha", ["poha", "pohe", "atukulu", "chivda"], "kg", 50, 20),
    ("sooji", ["sooji", "suji", "rava", "rawa"], "kg", 45, 20),
    ("batti", ["batti", "candle", "mombatti"], "piece", 5, 100),
    ("maggi", ["maggi", "noodles"], "packet", 14, 80),
]


def _connect(path: str | None = None) -> sqlite3.Connection:
    path = path or DB_PATH
    if path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


class Ledger:
    def __init__(self, path: str | None = None):
        self.conn = _connect(path)
        self.conn.executescript(SCHEMA)
        if not self.conn.execute("SELECT 1 FROM items LIMIT 1").fetchone():
            self.seed()

    @contextmanager
    def tx(self):
        try:
            yield self.conn
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def seed(self) -> None:
        with self.tx() as c:
            c.executemany("INSERT INTO customers(name, nickname, balance) VALUES (?,?,?)", SEED_CUSTOMERS)
            c.executemany("INSERT INTO suppliers(name, payable) VALUES (?,?)", SEED_SUPPLIERS)
            c.executemany(
                "INSERT INTO items(name, aliases, unit, price, stock) VALUES (?,?,?,?,?)",
                [(n, json.dumps(a), u, p, s) for n, a, u, p, s in SEED_ITEMS],
            )
            c.execute("INSERT OR REPLACE INTO settings VALUES ('lang', 'hi')")
            c.execute("INSERT OR REPLACE INTO settings VALUES ('shop', 'Sharma Kirana')")

    def reset(self) -> None:
        with self.tx() as c:
            for table in ("customers", "suppliers", "items", "entries", "settings"):
                c.execute(f"DELETE FROM {table}")
        self.seed()

    # ---- reads -------------------------------------------------------
    def customers(self) -> list[dict]:
        return [dict(r) for r in self.conn.execute("SELECT * FROM customers ORDER BY name, id")]

    def suppliers(self) -> list[dict]:
        return [dict(r) for r in self.conn.execute("SELECT * FROM suppliers ORDER BY name")]

    def items(self) -> list[dict]:
        out = []
        for r in self.conn.execute("SELECT * FROM items ORDER BY name"):
            d = dict(r)
            d["aliases"] = json.loads(d["aliases"])
            out.append(d)
        return out

    def item(self, item_id: int) -> dict | None:
        r = self.conn.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
        return dict(r) if r else None

    def customer(self, cid: int) -> dict | None:
        r = self.conn.execute("SELECT * FROM customers WHERE id=?", (cid,)).fetchone()
        return dict(r) if r else None

    def supplier(self, sid: int) -> dict | None:
        r = self.conn.execute("SELECT * FROM suppliers WHERE id=?", (sid,)).fetchone()
        return dict(r) if r else None

    def setting(self, key: str, default: str = "") -> str:
        r = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r["value"] if r else default

    def set_setting(self, key: str, value: str) -> None:
        with self.tx() as c:
            c.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (key, value))

    def today_entries(self) -> list[dict]:
        start = time.time() - (time.time() % 86400) - 19800  # midnight IST, close enough for a demo
        rows = self.conn.execute(
            "SELECT * FROM entries WHERE ts >= ? ORDER BY ts DESC", (start,)
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["lines"] = json.loads(d["lines"])
            out.append(d)
        return out

    def today_totals(self) -> dict:
        sales = udhaar = received = 0
        for e in self.today_entries():
            if e["undone"]:
                continue
            if e["kind"] == "sale":
                sales += e["total"]
                if e["mode"] == "udhaar":
                    udhaar += e["total"]
            elif e["kind"] == "payment":
                received += e["total"]
        return {"sales": sales, "udhaar": udhaar, "received": received}

    def add_customer(self, name: str, nickname: str = "") -> int:
        with self.tx() as c:
            cur = c.execute("INSERT INTO customers(name, nickname) VALUES (?,?)", (name, nickname))
            return int(cur.lastrowid)

    # ---- writes ------------------------------------------------------
    def apply_entry(self, card: dict, transcript: str = "") -> int:
        """Save a confirmed card. Returns the entry id."""
        kind = card["type"]
        total = int(card.get("total") or 0)
        lines = card.get("items") or []
        mode = card.get("mode")
        party_id = card.get("party_id")
        party_name = card.get("party_name")
        with self.tx() as c:
            if kind == "sale":
                for ln in lines:
                    c.execute("UPDATE items SET stock = stock - ? WHERE id=?", (ln["qty"], ln["item_id"]))
                if mode == "udhaar":
                    c.execute("UPDATE customers SET balance = balance + ? WHERE id=?", (total, party_id))
            elif kind == "payment":
                c.execute("UPDATE customers SET balance = balance - ? WHERE id=?", (total, party_id))
            elif kind == "purchase":
                for ln in lines:
                    c.execute("UPDATE items SET stock = stock + ? WHERE id=?", (ln["qty"], ln["item_id"]))
                if mode == "udhaar":
                    c.execute("UPDATE suppliers SET payable = payable + ? WHERE id=?", (total, party_id))
            else:
                raise ValueError(f"cannot save entry of type {kind}")
            cur = c.execute(
                "INSERT INTO entries(ts, kind, party_id, party_name, mode, total, lines, transcript)"
                " VALUES (?,?,?,?,?,?,?,?)",
                (time.time(), kind, party_id, party_name, mode, total, json.dumps(lines), transcript),
            )
            return int(cur.lastrowid)

    def undo(self, entry_id: int) -> bool:
        r = self.conn.execute("SELECT * FROM entries WHERE id=?", (entry_id,)).fetchone()
        if not r or r["undone"]:
            return False
        e = dict(r)
        lines = json.loads(e["lines"])
        with self.tx() as c:
            if e["kind"] == "sale":
                for ln in lines:
                    c.execute("UPDATE items SET stock = stock + ? WHERE id=?", (ln["qty"], ln["item_id"]))
                if e["mode"] == "udhaar":
                    c.execute("UPDATE customers SET balance = balance - ? WHERE id=?", (e["total"], e["party_id"]))
            elif e["kind"] == "payment":
                c.execute("UPDATE customers SET balance = balance + ? WHERE id=?", (e["total"], e["party_id"]))
            elif e["kind"] == "purchase":
                for ln in lines:
                    c.execute("UPDATE items SET stock = stock - ? WHERE id=?", (ln["qty"], ln["item_id"]))
                if e["mode"] == "udhaar":
                    c.execute("UPDATE suppliers SET payable = payable - ? WHERE id=?", (e["total"], e["party_id"]))
            c.execute("UPDATE entries SET undone=1 WHERE id=?", (entry_id,))
        return True

    def last_entry_id(self) -> int | None:
        r = self.conn.execute("SELECT id FROM entries WHERE undone=0 ORDER BY id DESC LIMIT 1").fetchone()
        return int(r["id"]) if r else None
