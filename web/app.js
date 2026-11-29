// Vyapa Voice front end. Books are light; holding the mic turns the screen to voice mode.
const $ = (id) => document.getElementById(id);
let S = null;              // last /api/state
let pending = null;        // card waiting for an answer or a tap
let lastTranscript = "";
let tab = "today";
let undoTimer = null;

const TRY = [
  "Ramesh ko do kilo cheeni aur ek tel udhaar, 180 rupaye",
  "Sunita ne 100 diye, UPI se",
  "Agarwal se 20 kilo cheeni aaya, 800 rupaye, baad mein dena hai",
  "aaj kitna udhaar gaya?",
  "Lakshmi ka kitna baaki hai?",
  "cheeni kitni bachi?",
  "Imran ko do kilo chawal",
  "Kavita ko ek doodh udhaar",
  "galat hai, cancel",
];
const SPEECH_LANG = { hi: "hi-IN", mr: "mr-IN", te: "te-IN", gu: "gu-IN", en: "en-IN" };

async function api(path, body) {
  const opts = body instanceof FormData ? { method: "POST", body }
    : body !== undefined ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
    : {};
  const r = await fetch(path, opts);
  return r.json();
}
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const tt = (k) => (S && S.text[k]) || k;
const il = (n) => (S && S.labels.items[n]) || n;
const ul = (u) => (S && S.labels.units[u]) || u;
const inr = (n) => Number(n || 0).toLocaleString("en-IN");
const initials = (name) => String(name || "?").split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();

// ---------------------------------------------------------------- books
async function load() { S = await api("/api/state"); render(); }

function render() {
  $("shop").textContent = S.shop;
  $("v-shop").textContent = `FY 2025-26 · ${S.shop}`;
  document.documentElement.lang = S.lang;
  const sel = $("lang");
  if (!sel.options.length) for (const [code, name] of Object.entries(S.langs)) sel.add(new Option(name, code));
  sel.value = S.lang;
  $("v-lang").textContent = S.langs[S.lang];
  const T = S.totals;
  $("t-collect").textContent = inr(T.to_collect);
  $("t-parties").textContent = T.parties_due;
  $("t-udhaar").textContent = inr(T.udhaar);
  $("t-sales").textContent = inr(T.sales);
  $("t-recv").textContent = inr(T.received);
  const L = { "l-collect": "to_collect", "l-parties": "parties", "l-udhaar": "udhaar", "l-sales": "sales", "l-recv": "received",
    "l-hold": "hold", "l-try": "try", "tab-today": "today", "tab-khata": "khata", "tab-stock": "stock_tab", "n-home": "home",
    "n-khata": "khata", "n-stock": "stock_tab", "l-heard": "heard", "l-redo": "redo", "l-save": "save_btn", "l-nothing": "nothing_saved" };
  for (const [id, key] of Object.entries(L)) $(id).textContent = tt(key);
  $("type-input").placeholder = tt("type");
  const missing = Object.entries(S.keys).filter(([, ok]) => !ok).map(([k]) => k.toUpperCase() + "_API_KEY");
  $("keys").hidden = !missing.length;
  $("keys").textContent = `${missing.join(", ")}: ${tt("key_not_set")}`;
  $("chips").innerHTML = TRY.map((s) => `<button type="button">${esc(s)}</button>`).join("");
  renderList();
}

function setTab(name) {
  tab = name;
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
  document.querySelectorAll(".dock .nav[data-tab]").forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
  renderList();
}

function renderList() {
  const el = $("list");
  if (tab === "today") {
    if (!S.entries.length) { el.innerHTML = `<p class="empty">${esc(tt("idle"))}</p>`; return; }
    el.innerHTML = S.entries.map((e) => {
      const what = e.lines.map((l) => `${l.qty} ${ul(l.unit)} ${il(l.name)}`).join(", ") || tt("kind_" + e.kind);
      return `<div class="row ${e.undone ? "undone" : ""}"><span class="av">${esc(initials(e.party_name))}</span>
        <div class="grow"><div>${esc(e.party_name || "—")}</div><div class="meta">${esc(what)}</div></div>
        <div class="amt"><div class="num">₹${inr(e.total)}</div><span class="tag ${esc(e.mode || "cash")}">${esc(tt(e.mode || "cash"))}</span></div></div>`;
    }).join("");
  } else if (tab === "khata") {
    const list = [...S.customers].sort((a, b) => b.balance - a.balance);
    el.innerHTML = list.map((c) => `<div class="row"><span class="av">${esc(initials(c.name))}</span>
      <div class="grow"><div>${esc(c.name)}</div><div class="meta">${esc(c.nickname)}</div></div>
      <div class="amt num ${c.balance > 0 ? "red" : ""}">₹${inr(c.balance)}</div></div>`).join("");
  } else {
    el.innerHTML = S.items.map((i) => {
      const pct = Math.max(4, Math.min(100, (i.stock / 100) * 100));
      return `<div class="row"><div class="grow"><div>${esc(il(i.name))}</div><div class="meta">₹${i.price} / ${esc(ul(i.unit))}</div>
        <div class="bar"><i class="${i.stock < 10 ? "low" : ""}" style="width:${pct}%"></i></div></div>
        <div class="amt num">${i.stock} <span class="meta">${esc(ul(i.unit))}</span></div></div>`;
    }).join("");
  }
}

// ---------------------------------------------------------------- voice mode
function openVoice() {
  if (!$("voice").hidden) return;
  $("voice").hidden = false;
  document.body.dataset.mode = "voice";
  document.querySelector('meta[name="theme-color"]').content = "#0b0d12";
  clearVoice();
  startWave();
}
function closeVoice() {
  $("voice").hidden = true;
  document.body.dataset.mode = "books";
  document.querySelector('meta[name="theme-color"]').content = "#e6eeff";
  pending = null;
  stopWave();
}
function clearVoice() {
  $("v-title").textContent = tt("listening");
  $("said").innerHTML = ""; $("ask").textContent = tt("hold"); $("clock").textContent = "00:00";
  $("heard-box").hidden = true; $("vcard").hidden = true; $("voice").classList.remove("has-card"); $("confirm").hidden = true; $("options").innerHTML = "";
}

function heardChips(card) {
  const out = [];
  if (card.party_name) out.push(card.party_name);
  for (const l of card.items || []) out.push(`${l.qty} ${ul(l.unit)} ${il(l.name)}`);
  if (card.mode) out.push(tt(card.mode));
  if (card.total) out.push(`₹${inr(card.total)}`);
  return out.map((c) => `<span>${esc(c)}</span>`).join("");
}

function cardHtml(card) {
  const cust = card.party_id && card.type !== "purchase" ? S.customers.find((c) => c.id === card.party_id) : null;
  const rows = [[card.type === "purchase" ? tt("supplier") : tt("party"),
    esc(card.party_name || "—") + (card.party_nick ? ` <span class="meta">· ${esc(card.party_nick)}</span>` : "")]];
  for (const l of card.items || []) rows.push([tt("item"), `${esc(il(l.name))} × ${l.qty} ${esc(ul(l.unit))} <span class="check">₹${l.price}</span>`]);
  if (card.mode) rows.push([tt("mode_l"), esc(tt(card.mode))]);
  rows.push([tt("this_bill"), `₹${inr(card.total)}`]);
  if (cust) {
    const old = cust.balance;
    const after = card.type === "payment" ? old - card.total : card.mode === "udhaar" ? old + card.total : old;
    rows.push([tt("old_udhaar"), `₹${inr(old)}`]);
    rows.push([tt("total_due"), `₹${inr(after)}`]);
  }
  const title = `${tt("kind_" + card.type)}${card.party_name ? " · " + esc(card.party_name) : ""}`;
  return `<div class="title">${title}</div>` +
    rows.map((r, i) => `<div class="vrow ${i === rows.length - 1 ? "total" : ""}"><span>${r[0]}</span><b>${r[1]}</b></div>`).join("");
}

function play(result) {
  if (result.audio) {
    const p = $("player"); p.src = "data:audio/wav;base64," + result.audio; p.play().catch(() => {});
  } else if (result.say && "speechSynthesis" in window) {
    const u = new SpeechSynthesisUtterance(result.say);
    u.lang = SPEECH_LANG[S.lang] || "hi-IN";
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  }
}

function show(result) {
  openVoice();
  if (result.transcript) lastTranscript = result.transcript;
  const card = result.card;
  const saidText = result.transcript || lastTranscript;
  $("said").innerHTML = saidText ? esc(saidText) + (card && card.total ? `<span class="rs">₹${inr(card.total)}</span>` : "") : "";
  $("heard-box").hidden = !card;
  $("voice").classList.toggle("has-card", !!card);
  if (card) $("hchips").innerHTML = heardChips(card);
  $("vcard").hidden = !card || result.status === "saved";
  if (card) $("vcard").innerHTML = cardHtml(card);
  $("ask").textContent = result.status === "card" ? result.say : (result.say || "");
  $("options").innerHTML = (result.options || []).map((o) => `<button type="button" data-v="${esc(o.value)}">${esc(o.label)}</button>`).join("");
  $("confirm").hidden = result.status !== "card";
  $("v-title").textContent = result.status === "card" ? tt("check_save") : tt("listening");
  pending = (result.status === "ask" || result.status === "card") ? card : null;
  play(result);
  if (result.status === "saved" || result.status === "undone") {
    const c = result.card;
    closeVoice();
    toast(result.status === "saved" ? `${tt("saved")} · ${c.party_name || ""} ₹${inr(c.total)}` : tt("undone"),
      result.status === "saved" ? result.entry_id : null);
    load();
  } else if (result.status === "answer" || result.status === "cancelled") {
    load();
  }
}

function toast(text, entryId) {
  clearTimeout(undoTimer);
  $("toast").hidden = false;
  $("toast-text").textContent = text;
  $("undo-btn").hidden = !entryId;
  $("undo-btn").textContent = tt("undo");
  $("undo-btn").onclick = async () => { $("toast").hidden = true; const r = await api(`/api/undo/${entryId}`, {}); play(r); toast(r.say, null); load(); };
  const bar = $("undo-bar");
  bar.style.transition = "none"; bar.style.width = "100%";
  requestAnimationFrame(() => requestAnimationFrame(() => { bar.style.transition = "width 5s linear"; bar.style.width = "0%"; }));
  undoTimer = setTimeout(() => { $("toast").hidden = true; }, 5000);
}

async function sendText(text) {
  if (!text.trim()) return;
  lastTranscript = text;
  show(await api("/api/turn", { text, pending }));
}

// ---------------------------------------------------------------- live wave
const wave = { raf: 0, level: 0.18, target: 0.18, t: 0, analyser: null, data: null };
function startWave() {
  const cv = $("wave"), ctx = cv.getContext("2d");
  const draw = () => {
    const dpr = window.devicePixelRatio || 1;
    const w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== w * dpr) { cv.width = w * dpr; cv.height = h * dpr; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (wave.analyser) {
      wave.analyser.getByteTimeDomainData(wave.data);
      let sum = 0; for (const v of wave.data) sum += (v - 128) ** 2;
      wave.target = Math.min(1, 0.15 + Math.sqrt(sum / wave.data.length) / 28);
    }
    wave.level += (wave.target - wave.level) * 0.12;
    wave.t += 0.035;
    const n = 14;
    for (let i = 0; i < n; i++) {
      const ph = i * 0.16 + wave.t;
      ctx.beginPath();
      for (let x = 0; x <= w; x += 4) {
        const u = x / w, env = Math.sin(Math.PI * u) ** 1.4;
        const y = h / 2 + env * h * 0.4 * wave.level * Math.sin(u * 9.5 + ph) * Math.cos(u * 3.1 - ph * 0.7) + (i - n / 2) * 0.9;
        x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.strokeStyle = "rgba(90,140,255,.55)"; ctx.lineWidth = 0.9;
      ctx.shadowColor = "rgba(3,70,255,.9)"; ctx.shadowBlur = 10;
      ctx.stroke();
    }
    wave.raf = requestAnimationFrame(draw);
  };
  cancelAnimationFrame(wave.raf);
  wave.raf = requestAnimationFrame(draw);
}
function stopWave() { cancelAnimationFrame(wave.raf); wave.analyser = null; wave.target = 0.18; }

// ---------------------------------------------------------------- recording
let rec = null, chunks = [], recognizer = null, clockTimer = null, audioCtx = null;

function startClock() {
  const t0 = Date.now();
  clearInterval(clockTimer);
  clockTimer = setInterval(() => {
    const s = Math.floor((Date.now() - t0) / 1000);
    $("clock").textContent = `00:${String(s).padStart(2, "0")}`;
  }, 250);
}

function browserRecognizer() {
  const R = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!R) return null;
  const r = new R();
  r.lang = SPEECH_LANG[S.lang] || "hi-IN";
  r.interimResults = true;
  r.onresult = (e) => {
    const res = e.results[e.results.length - 1];
    $("said").textContent = res[0].transcript;
    if (res.isFinal) sendText(res[0].transcript);
  };
  r.onerror = () => show({ status: "retry", say: tt("retry") });
  return r;
}

async function startTalk() {
  if (rec || recognizer) return;
  openVoice();
  $("v-title").textContent = tt("listening");
  $("ask").textContent = "";
  document.querySelectorAll(".mic").forEach((m) => m.classList.add("rec"));
  startClock();
  if (S.keys.sarvam && navigator.mediaDevices && window.MediaRecorder) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { noiseSuppression: true, echoCancellation: true } });
      audioCtx = audioCtx || new AudioContext();
      const src = audioCtx.createMediaStreamSource(stream);
      wave.analyser = audioCtx.createAnalyser(); wave.analyser.fftSize = 512;
      wave.data = new Uint8Array(wave.analyser.fftSize);
      src.connect(wave.analyser);
      chunks = [];
      rec = new MediaRecorder(stream);
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        wave.analyser = null; wave.target = 0.45;
        const blob = new Blob(chunks, { type: rec.mimeType || "audio/webm" });
        rec = null;
        const fd = new FormData();
        fd.append("audio", blob, blob.type.includes("mp4") ? "clip.m4a" : "clip.webm");
        if (pending) fd.append("pending", JSON.stringify(pending));
        document.querySelectorAll(".mic").forEach((m) => m.classList.add("busy"));
        try { show(await api("/api/voice", fd)); } finally {
          document.querySelectorAll(".mic").forEach((m) => m.classList.remove("busy"));
          wave.target = 0.18;
        }
      };
      rec.start();
      return;
    } catch (err) { rec = null; }
  }
  wave.target = 0.6;
  recognizer = browserRecognizer();
  if (recognizer) recognizer.start();
  else show({ status: "retry", say: `${tt("key_not_set")}: SARVAM_API_KEY` });
}

function stopTalk() {
  document.querySelectorAll(".mic").forEach((m) => m.classList.remove("rec"));
  clearInterval(clockTimer);
  if (rec && rec.state === "recording") rec.stop();
  if (recognizer) { recognizer.stop(); recognizer = null; }
}

// ---------------------------------------------------------------- wiring
for (const id of ["mic", "v-mic"]) {
  $(id).addEventListener("pointerdown", (e) => { e.preventDefault(); startTalk(); });
  ["pointerup", "pointerleave", "pointercancel"].forEach((ev) => $(id).addEventListener(ev, stopTalk));
}
$("say-bar").addEventListener("click", openVoice);
document.addEventListener("keydown", (e) => { if (e.code === "Space" && e.target === document.body && !e.repeat) { e.preventDefault(); startTalk(); } });
document.addEventListener("keyup", (e) => { if (e.code === "Space" && e.target === document.body) stopTalk(); });
$("type-form").addEventListener("submit", (e) => { e.preventDefault(); const v = $("type-input").value; $("type-input").value = ""; sendText(v); });
$("chips").addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") sendText(e.target.textContent); });
$("options").addEventListener("click", async (e) => {
  const b = e.target.closest("button");
  if (b && pending) show(await api("/api/choose", { card: pending, value: b.dataset.v }));
});
$("ok").addEventListener("click", async () => { if (pending) show(await api("/api/save", { card: pending, transcript: lastTranscript })); });
$("redo").addEventListener("click", () => { pending = null; lastTranscript = ""; clearVoice(); });
$("v-close").addEventListener("click", () => { closeVoice(); load(); });
$("lang").addEventListener("change", async (e) => { S = await api("/api/settings", { lang: e.target.value }); render(); });
$("tabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) setTab(b.dataset.tab); });
document.querySelectorAll(".dock .nav[data-tab]").forEach((b) => b.addEventListener("click", () => setTab(b.dataset.tab)));
$("reset-btn").addEventListener("click", async () => { if (confirm("Reset demo data?")) { S = await api("/api/reset", {}); render(); } });

load();
