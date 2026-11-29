// Vyapa Voice front end: hold to talk, read the card, tap once.
const $ = (id) => document.getElementById(id);
let S = null;            // last /api/state
let pending = null;      // card waiting for an answer or a confirm
let lastTranscript = "";
let tab = "today";
let undoTimer = null;

const TRY = [
  "Ramesh ko do kilo cheeni aur ek tel udhaar, 180 rupaye",
  "Sunita ne 100 diye, UPI se",
  "Agarwal se 20 kilo cheeni aaya, 800 rupaye, baad mein dena hai",
  "aaj kitna udhaar gaya?",
  "Sunita ka kitna baaki hai?",
  "cheeni kitni bachi?",
  "Imran ko do kilo chawal",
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

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
function tt(key) { return (S && S.text[key]) || key; }
function il(name) { return (S && S.labels.items[name]) || name; }
function ul(unit) { return (S && S.labels.units[unit]) || unit; }
let idle = true;

async function load() {
  S = await api("/api/state");
  render();
}

function render() {
  $("shop").textContent = S.shop;
  document.documentElement.lang = S.lang;
  const sel = $("lang");
  if (!sel.options.length) {
    for (const [code, name] of Object.entries(S.langs)) sel.add(new Option(name, code));
  }
  sel.value = S.lang;
  $("t-sales").textContent = S.totals.sales;
  $("t-udhaar").textContent = S.totals.udhaar;
  $("t-recv").textContent = S.totals.received;
  $("hint").textContent = tt("hold");
  $("l-sales").textContent = tt("sales");
  $("l-udhaar").textContent = tt("udhaar");
  $("l-recv").textContent = tt("received");
  $("l-try").textContent = tt("try");
  $("tab-today").textContent = tt("today");
  $("tab-khata").textContent = tt("khata");
  $("tab-stock").textContent = tt("stock_tab");
  $("type-input").placeholder = tt("type");
  if (idle) $("say").textContent = tt("idle");
  const missing = Object.entries(S.keys).filter(([, ok]) => !ok).map(([k]) => k);
  $("keys").hidden = missing.length === 0;
  $("keys").textContent = missing.map((k) => `${k}: ${tt("key_not_set")}`).join(" · ");
  $("chips").innerHTML = TRY.map((s) => `<button type="button">${esc(s)}</button>`).join("");
  renderList();
}

function renderList() {
  const el = $("list");
  if (tab === "today") {
    if (!S.entries.length) { el.innerHTML = `<p class="empty">—</p>`; return; }
    el.innerHTML = S.entries.map((e) => {
      const what = e.lines.map((l) => `${l.qty} ${ul(l.unit)} ${il(l.name)}`).join(", ") || e.kind;
      return `<div class="row ${e.undone ? "undone" : ""}"><div><div>${esc(e.party_name || "—")}</div>
        <div class="meta">${esc(what)}</div></div><div><b>${e.total}</b>
        <span class="tag ${esc(e.mode || "none")}">${esc(tt(e.mode || "cash"))}</span></div></div>`;
    }).join("");
  } else if (tab === "khata") {
    el.innerHTML = S.customers.map((c) => `<div class="row"><div><div>${esc(c.name)}</div>
      <div class="meta">${esc(c.nickname)}</div></div><b>${c.balance}</b></div>`).join("");
  } else {
    el.innerHTML = S.items.map((i) => `<div class="row"><div><div>${esc(il(i.name))}</div>
      <div class="meta">₹${i.price} / ${esc(ul(i.unit))}</div></div><b>${i.stock} ${esc(ul(i.unit))}</b></div>`).join("");
  }
}

function cardHtml(c) {
  const who = c.party_name || "—";
  const lines = (c.items || []).map((l) => `<li><span>${l.qty} ${esc(ul(l.unit))} ${esc(il(l.name))}</span><b>₹${l.amount}</b></li>`).join("");
  const mode = c.mode ? `<span class="tag ${c.mode}">${esc(tt(c.mode))}</span>` : `<span class="tag none">?</span>`;
  return `<div class="kind">${esc(c.type)}</div><div class="who">${esc(who)}</div>
    ${c.party_nick ? `<div class="nick">${esc(c.party_nick)}</div>` : ""}
    ${lines ? `<ul>${lines}</ul>` : ""}
    <div class="sum"><b>₹${c.total}</b>${mode}</div>`;
}

function play(result) {
  if (result.audio) {
    const p = $("player");
    p.src = "data:audio/wav;base64," + result.audio;
    p.play().catch(() => {});
  } else if (result.say && "speechSynthesis" in window) {
    const u = new SpeechSynthesisUtterance(result.say);
    u.lang = SPEECH_LANG[S.lang] || "hi-IN";
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  }
}

function show(result) {
  idle = false;
  if (result.transcript !== undefined) lastTranscript = result.transcript || lastTranscript;
  $("heard").hidden = !result.transcript;
  $("heard").textContent = result.transcript || "";
  $("say").textContent = result.say || "";
  const card = result.card;
  $("card").hidden = !card || result.status === "saved";
  if (card) $("card").innerHTML = cardHtml(card);
  $("options").innerHTML = (result.options || []).map((o) =>
    `<button type="button" data-v="${esc(o.value)}">${esc(o.label)}</button>`).join("");
  pending = (result.status === "ask" || result.status === "card") ? card : null;
  $("actions").hidden = result.status !== "card";
  if (result.status === "saved") {
    const c = result.card;
    startUndo(result.entry_id, `${c.party_name || ""} · ₹${c.total} ${c.mode ? tt(c.mode) : ""}`);
  }
  play(result);
  if (["saved", "undone", "answer"].includes(result.status)) load();
}

function startUndo(entryId, text) {
  clearTimeout(undoTimer);
  $("undo").hidden = false;
  $("undo-text").textContent = text;
  $("undo-btn").textContent = tt("undo");
  $("undo-btn").onclick = async () => { $("undo").hidden = true; show(await api(`/api/undo/${entryId}`, {})); };
  const bar = $("undo-bar");
  bar.style.transition = "none"; bar.style.width = "100%";
  requestAnimationFrame(() => requestAnimationFrame(() => { bar.style.transition = "width 5s linear"; bar.style.width = "0%"; }));
  undoTimer = setTimeout(() => { $("undo").hidden = true; }, 5000);
}

async function sendText(text) {
  if (!text.trim()) return;
  show(await api("/api/turn", { text, pending }));
}

// ---- recording -------------------------------------------------------
let rec = null, chunks = [], recognizer = null;

function browserRecognizer() {
  const R = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!R) return null;
  const r = new R();
  r.lang = SPEECH_LANG[S.lang] || "hi-IN";
  r.interimResults = false;
  r.onresult = (e) => sendText(e.results[0][0].transcript);
  r.onerror = () => show({ status: "retry", say: tt("retry") });
  return r;
}

async function startTalk() {
  if (rec || recognizer) return;
  $("mic").classList.add("rec");
  if (S.keys.sarvam && navigator.mediaDevices && window.MediaRecorder) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { noiseSuppression: true, echoCancellation: true } });
      chunks = [];
      rec = new MediaRecorder(stream);
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunks, { type: rec.mimeType || "audio/webm" });
        rec = null;
        const fd = new FormData();
        fd.append("audio", blob, (blob.type.includes("mp4") ? "clip.m4a" : "clip.webm"));
        if (pending) fd.append("pending", JSON.stringify(pending));
        $("mic").classList.add("busy");
        try { show(await api("/api/voice", fd)); } finally { $("mic").classList.remove("busy"); }
      };
      rec.start();
      return;
    } catch (err) { rec = null; }
  }
  recognizer = browserRecognizer();
  if (recognizer) recognizer.start();
  else show({ status: "retry", say: `${tt("key_not_set")}: SARVAM_API_KEY` });
}

function stopTalk() {
  $("mic").classList.remove("rec");
  if (rec && rec.state === "recording") rec.stop();
  if (recognizer) { recognizer.stop(); recognizer = null; }
}

// ---- wiring ----------------------------------------------------------
$("mic").addEventListener("pointerdown", (e) => { e.preventDefault(); startTalk(); });
["pointerup", "pointerleave", "pointercancel"].forEach((ev) => $("mic").addEventListener(ev, stopTalk));
document.addEventListener("keydown", (e) => { if (e.code === "Space" && e.target === document.body && !e.repeat) { e.preventDefault(); startTalk(); } });
document.addEventListener("keyup", (e) => { if (e.code === "Space" && e.target === document.body) stopTalk(); });

$("type-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const v = $("type-input").value; $("type-input").value = "";
  sendText(v);
});
$("chips").addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") sendText(e.target.textContent); });
$("options").addEventListener("click", async (e) => {
  const b = e.target.closest("button");
  if (b && pending) show(await api("/api/choose", { card: pending, value: b.dataset.v }));
});
$("ok").addEventListener("click", async () => { if (pending) show(await api("/api/save", { card: pending, transcript: lastTranscript })); });
$("no").addEventListener("click", () => { pending = null; show({ status: "cancelled", say: tt("undone") }); });
$("lang").addEventListener("change", async (e) => { S = await api("/api/settings", { lang: e.target.value }); render(); });
document.querySelector(".tabs").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  tab = b.dataset.tab;
  document.querySelectorAll(".tabs button").forEach((x) => x.classList.toggle("on", x === b));
  renderList();
});

load();
