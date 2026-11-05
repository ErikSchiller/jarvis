// Jarvis chat page. Plain JS, no build step.
const $ = (s) => document.querySelector(s);
const log = $("#log"), form = $("#form"), input = $("#input"), send = $("#send");
const side = $("#side"), tabs = $("#tabs"), panel = $("#panel");
let skills = [];
let activeTab = null;

// ---------- small per-browser preferences (safe if storage is blocked) ----------
const prefs = {
  get(k, d) { try { return localStorage.getItem("jarvis." + k) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("jarvis." + k, v); } catch { /* private mode */ } },
};

const SUGGESTIONS = {
  core: ["What can you do?"],
  tasks: ["Remind me every weekday at 8 to check my email", "What's on my list?"],
  notes: ["Save a note: gift ideas for mum", "What notes do I have?"],
  memory: ["Remember that I prefer short answers", "What do you know about me?"],
  documents: ["What do my documents say about…"],
};

// ---------- helpers ----------
async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || res.statusText);
  return data;
}
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = (iso) => iso ? new Date(iso).toLocaleString([], { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }) : "";

// Minimal, safe markdown: escape everything first, then add a few formats back.
function md(text) {
  const lines = esc(text).split("\n");
  const out = [];
  let list = null;
  for (const raw of lines) {
    let line = raw
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
      .replace(/\(([^()]+?\.(?:pdf|md|txt)(?:, p\. \d+)?)\)/gi, '<span class="cite">$1</span>');
    const item = line.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)$/);
    const head = line.match(/^#{1,4}\s+(.*)$/);
    if (item) { if (!list) { list = []; } list.push(`<li>${item[1]}</li>`); continue; }
    if (list) { out.push(`<ul>${list.join("")}</ul>`); list = null; }
    out.push(head ? `<strong>${head[1]}</strong>` : line);
  }
  if (list) out.push(`<ul>${list.join("")}</ul>`);
  return out.join("<br>").replace(/<br>(<ul>)/g, "$1").replace(/(<\/ul>)<br>/g, "$1");
}

function bubble(role, text, actions = []) {
  $("#empty")?.remove();
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  if (role === "assistant" || role === "briefing") el.innerHTML = md(text);
  else el.textContent = text;
  if (actions.length) {
    const row = document.createElement("div");
    row.className = "actions";
    actions.forEach((a) => {
      const chip = document.createElement("span");
      chip.className = "action";
      chip.textContent = "⚙ " + a.tool.replaceAll("_", " ");
      chip.title = a.result;
      row.append(chip);
    });
    el.append(row);
  }
  log.append(el);
  log.scrollTop = log.scrollHeight;
  return el;
}

function setThinking(on) {
  document.body.classList.toggle("thinking", on);
  send.disabled = on;
}

// ---------- chat ----------
async function sendMessage(text, { spoken = false } = {}) {
  bubble("user", text);
  setThinking(true);
  try {
    const { reply, actions } = await api("/api/chat", { method: "POST", body: JSON.stringify({ message: text }) });
    bubble("assistant", reply, actions);
    if (spoken || speakReplies) voice?.speak(reply);
    if (actions.length) refreshPanel();
  } catch (e) {
    bubble("error", e.message);
  } finally {
    setThinking(false);
    input.focus();
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text || send.disabled) return;
  input.value = "";
  input.style.height = "auto";
  sendMessage(text);
});
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});
input.addEventListener("input", () => { input.style.height = "auto"; input.style.height = input.scrollHeight + "px"; });

$("#clear").addEventListener("click", async () => {
  if (!log.querySelector(".msg")) return;
  await api("/api/history", { method: "DELETE" });
  location.reload();
});
$("#toggle-side").addEventListener("click", () => side.classList.toggle("closed"));

// ---------- voice ----------
const V = window.JarvisVoice;
const micBtn = $("#mic"), speakBtn = $("#speak-toggle"), langSel = $("#lang");
let speakReplies = prefs.get("speak", "0") === "1";
const voice = V ? V.createVoice({ lang: prefs.get("lang", V.pickLang(navigator.language)), onState: () => micBtn.classList.toggle("on", voice.listening) }) : null;

function renderSpeakBtn() {
  speakBtn.setAttribute("aria-pressed", String(speakReplies));
  speakBtn.innerHTML = speakReplies ? '🔊<span class="label"> Voice on</span>' : '🔈<span class="label"> Voice off</span>';
  speakBtn.title = speakReplies ? "Reading replies aloud — click to stop" : "Read replies aloud";
}

if (voice) {
  langSel.value = voice.lang;
  langSel.onchange = () => { voice.lang = langSel.value; prefs.set("lang", voice.lang); };
  if (voice.canSpeak) {
    speakBtn.hidden = false;
    renderSpeakBtn();
    speakBtn.onclick = () => {
      speakReplies = !speakReplies;
      prefs.set("speak", speakReplies ? "1" : "0");
      if (!speakReplies) voice.stopSpeaking();
      renderSpeakBtn();
    };
  }
  if (voice.canListen) {
    micBtn.hidden = false;
    langSel.hidden = false;
    const toggleMic = () => {
      if (voice.listening) return voice.stopListening();
      input.value = "";
      voice.listen(
        (partial) => { input.value = partial; },
        (final) => { input.value = ""; sendMessage(final, { spoken: true }); },
        (err) => bubble("error", err === "not-allowed" ? "Microphone blocked — allow it in the browser's address bar." : `Voice error: ${err}`),
      );
    };
    micBtn.onclick = toggleMic;
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "m") { e.preventDefault(); toggleMic(); }
    });
  } else {
    micBtn.hidden = false;
    micBtn.disabled = true;
    micBtn.title = "Voice input needs Chrome, Edge or Safari";
  }
}

// ---------- side panel ----------
const PANELS = {
  tasks: {
    label: "Tasks",
    async render() {
      const items = await api("/api/tasks");
      if (!items.length) return `<p class="none">No tasks yet.</p>`;
      return items.map((t) => `
        <div class="item ${t.done ? "done" : ""}">
          <input type="checkbox" data-toggle="${t.id}" ${t.done ? "checked" : ""} aria-label="Done">
          <div class="body"><div class="text">${esc(t.text)}</div>
            ${t.remind_at ? `<div class="meta">⏰ ${fmt(t.remind_at)}${t.repeat && !t.done ? ` · 🔁 ${esc(t.repeat)}` : ""}</div>` : ""}</div>
          <button class="x" data-del="/api/tasks/${t.id}" title="Delete">×</button>
        </div>`).join("");
    },
  },
  notes: {
    label: "Notes",
    async render() {
      const items = await api("/api/notes");
      if (!items.length) return `<p class="none">No notes yet.</p>`;
      return items.map((n) => `
        <div class="item"><div class="body">
          <div class="note-title">${esc(n.title)}</div>
          <div class="meta">${esc(n.body).slice(0, 160)}</div></div>
          <button class="x" data-del="/api/notes/${n.id}" title="Delete">×</button>
        </div>`).join("");
    },
  },
  memory: {
    label: "Memory",
    async render() {
      const items = await api("/api/memories");
      if (!items.length) return `<p class="none">Nothing remembered yet.</p>`;
      return items.map((m) => `
        <div class="item"><div class="body">${esc(m.fact)}</div>
          <button class="x" data-del="/api/memories/${m.id}" title="Forget">×</button></div>`).join("");
    },
  },
  documents: {
    label: "Docs",
    async render() {
      const [items, st] = await Promise.all([api("/api/documents"), api("/api/documents/status")]);
      const sem = st.semantic.startsWith("ready") ? "Semantic + keyword search"
        : st.semantic.startsWith("loading") ? "Loading search model… (first time downloads ~220 MB)"
        : "Keyword search only";
      const list = items.length ? items.map((d) => `
        <div class="item"><div class="body">
          <div class="note-title">📄 ${esc(d.name)}</div>
          <div class="meta">${d.kind === "pdf" ? `${d.pages} page${d.pages === 1 ? "" : "s"} · ` : ""}${d.chunks} chunks${d.embedded < d.chunks ? " · indexing…" : ""}</div></div>
          <button class="x" data-del="/api/documents/${d.id}" title="Remove">×</button>
        </div>`).join("") : `<p class="none">No documents yet.<br>Add PDFs or notes and ask Jarvis about them.</p>`;
      return `
        <label class="upload"><input type="file" id="doc-file" accept=".pdf,.md,.txt" multiple hidden>
          <span>＋ Add PDF, .md or .txt</span><small>or drop files on the chat</small></label>
        <div class="meta center">${sem}</div>${list}`;
    },
  },
};

async function uploadFiles(files) {
  for (const f of files) {
    const note = bubble("reminder", `📄 Adding ${f.name}…`);
    const body = new FormData();
    body.append("file", f);
    try {
      const res = await fetch("/api/documents", { method: "POST", body });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || res.statusText);
      note.textContent = `📄 ${data.name} added — ${data.chunks} chunks. Ask me anything about it.`;
    } catch (e) {
      note.className = "msg error";
      note.textContent = `Couldn't add ${f.name}: ${e.message}`;
    }
  }
  if (activeTab !== "documents") [...tabs.children].find((b) => b.textContent === "Docs")?.click();
  else refreshPanel();
}

async function refreshPanel() {
  if (!activeTab) return;
  try { panel.innerHTML = await PANELS[activeTab].render(); }
  catch (e) { panel.innerHTML = `<p class="none">${esc(e.message)}</p>`; }
}

function buildTabs() {
  const available = Object.keys(PANELS).filter((k) => skills.includes(k));
  if (!available.length) return;
  side.hidden = false;
  if (window.innerWidth <= 820) side.classList.add("closed");
  available.forEach((key, i) => {
    const b = document.createElement("button");
    b.textContent = PANELS[key].label;
    b.onclick = () => { activeTab = key; [...tabs.children].forEach((c) => c.classList.toggle("on", c === b)); refreshPanel(); };
    tabs.append(b);
    if (i === 0) b.click();
  });
}

panel.addEventListener("click", async (e) => {
  const t = e.target;
  if (t.dataset.del) { await api(t.dataset.del, { method: "DELETE" }); refreshPanel(); }
});
panel.addEventListener("change", async (e) => {
  const t = e.target;
  if (t.id === "doc-file" && t.files.length) { uploadFiles([...t.files]); return; }
  if (t.dataset.toggle) {
    await api(`/api/tasks/${t.dataset.toggle}`, { method: "PATCH", body: JSON.stringify({ done: t.checked }) });
    refreshPanel();
  }
});

["dragover", "drop"].forEach((ev) => document.addEventListener(ev, (e) => {
  if (!skills.includes("documents") || !e.dataTransfer?.types.includes("Files")) return;
  e.preventDefault();
  document.body.classList.toggle("dropping", ev === "dragover");
  if (ev === "drop") uploadFiles([...e.dataTransfer.files]);
}));
document.addEventListener("dragleave", (e) => { if (!e.relatedTarget) document.body.classList.remove("dropping"); });

// ---------- reminders ----------
async function checkReminders() {
  try {
    const due = await api("/api/reminders/due");
    due.forEach((r) => {
      bubble("reminder", `⏰ Reminder: ${r.text}`);
      if (speakReplies) voice?.speak(`Reminder: ${r.text}`);
      if ("Notification" in window && Notification.permission === "granted") new Notification("Jarvis", { body: r.text });
    });
    if (due.length) refreshPanel();
  } catch { /* server restarting — try again next tick */ }
}

// ---------- start ----------
(async function init() {
  const health = await api("/api/health");
  skills = health.skills || [];
  const status = $("#status");
  if (!health.has_key) { status.textContent = "No API key — see README"; status.classList.add("warn"); }
  else status.textContent = health.model;

  const chips = $("#chips");
  ["core", ...skills].flatMap((k) => SUGGESTIONS[k] || []).slice(0, 5).forEach((s) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = s; b.onclick = () => sendMessage(s);
    chips.append(b);
  });

  const history = await api("/api/history");
  history.forEach((m) => bubble(m.role, m.text));

  buildTabs();
  if (skills.includes("tasks")) {
    try {
      const { text } = await api("/api/briefing");
      if (text) {
        bubble("briefing", text);
        if (speakReplies) voice?.speak(text);
      }
    } catch { /* briefing is a nice-to-have */ }
    if ("Notification" in window && Notification.permission === "default") {
      document.addEventListener("click", () => Notification.requestPermission(), { once: true });
    }
    checkReminders();
    setInterval(checkReminders, 20000);
  }
  input.focus();
})();
