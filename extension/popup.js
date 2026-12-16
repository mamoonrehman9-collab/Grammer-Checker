const API = "https://grammarlens-red.vercel.app/api/check";
const $ = (id) => document.getElementById(id);
const input = $("input");
let issues = [];
let timer;

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function say(t) { $("msg").textContent = t || ""; }

async function check() {
  const text = input.value;
  $("count").textContent = text.length + " / 5000";
  if (!text.trim()) { issues = []; render({ words: 0, spelling: 0, grammar: 0, style: 0 }, null); return; }
  if (text.length > 5000) { say("Please keep the text under 5,000 characters."); return; }
  say("Checking...");
  try {
    const r = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!r.ok) throw new Error("Server error " + r.status);
    const d = await r.json();
    issues = d.issues;
    say("");
    render(d.stats, d.readability);
  } catch (e) {
    say("Could not reach the GrammarLens server. Check your internet and try again.");
  }
}

function render(st, rd) {
  $("sWords").textContent = st.words;
  $("sSpell").textContent = st.spelling;
  $("sGram").textContent = st.grammar;
  $("sStyle").textContent = st.style || 0;
  $("read").innerHTML = rd && st.words
    ? "Readability: <b>" + esc(rd.label) + "</b> (ease " + rd.reading_ease + ", grade " + rd.grade_level + ")"
    : "";

  const text = input.value;
  const box = $("issues");
  if (!text.trim()) box.innerHTML = "";
  else if (!issues.length) box.innerHTML = '<div class="empty">No issues found. Clean writing.</div>';
  else box.innerHTML = issues.map((it, i) =>
    '<div class="issue ' + it.type + '"><small>' + it.type + "</small><p>" + esc(it.message) +
    (it.suggestion ? "<br><s>" + esc(it.text || "(end)") + "</s> &rarr; <b>" + esc(it.suggestion) + "</b>" : "") +
    "</p>" + (it.suggestion ? '<button class="fix" data-i="' + i + '">Apply fix</button>' : "") + "</div>").join("");

  const pv = $("preview");
  if (!text.trim() || !issues.length) { pv.style.display = "none"; return; }
  pv.style.display = "block";
  let out = "", last = 0;
  for (const it of issues) {
    if (it.start < last) continue;
    out += esc(text.slice(last, it.start));
    if (it.end > it.start) out += '<mark class="' + it.type + '" title="' + esc(it.message) + '">' + esc(text.slice(it.start, it.end)) + "</mark>";
    last = Math.max(last, it.end);
  }
  pv.innerHTML = out + esc(text.slice(last));
}

function applyFix(i) {
  const it = issues[i];
  if (!it || !it.suggestion) return;
  input.value = input.value.slice(0, it.start) + it.suggestion + input.value.slice(it.end);
  check();
}

function fixAll() {
  let text = input.value, limit = Infinity;
  const list = issues.filter((x) => x.suggestion).sort((a, b) => b.start - a.start || b.end - a.end);
  for (const it of list) {
    if (it.end > limit) continue;
    text = text.slice(0, it.start) + it.suggestion + text.slice(it.end);
    limit = it.start;
  }
  input.value = text;
  check();
}

async function useSelection() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const res = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => String(window.getSelection()),
    });
    const sel = (res && res[0] && res[0].result) || "";
    if (!sel.trim()) { say("Select some text on the page first, then press this button."); return; }
    input.value = sel.slice(0, 5000);
    check();
  } catch (e) {
    say("Chrome does not allow reading this page. Paste the text instead.");
  }
}

$("issues").addEventListener("click", (e) => {
  if (e.target.classList.contains("fix")) applyFix(Number(e.target.dataset.i));
});
$("checkBtn").addEventListener("click", check);
$("fixAllBtn").addEventListener("click", fixAll);
$("selBtn").addEventListener("click", useSelection);
$("copyBtn").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(input.value); say("Copied."); }
  catch (e) { say("Could not copy. Select the text and press Ctrl+C."); }
});
input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(check, 700); });

// Opened from the right-click menu: load the saved selection and check it.
if (new URLSearchParams(location.search).get("from") === "menu") {
  chrome.storage.local.get("pendingText").then((d) => {
    if (d.pendingText) { input.value = d.pendingText; check(); }
  });
}
render({ words: 0, spelling: 0, grammar: 0, style: 0 }, null);
