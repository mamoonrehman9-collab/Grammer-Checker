
(() => {
  if (window.__grammarLensInlineLoaded) return;
  window.__grammarLensInlineLoaded = true;

  const API = "https://grammarlens-red.vercel.app/api/check";
  const MAX_LENGTH = 5000;

  let activeField = null;
  let timer = null;
  let requestId = 0;
  let currentIssues = [];

  const host = document.createElement("div");
  host.id = "grammarlens-inline-host";

  Object.assign(host.style, {
    position: "fixed",
    zIndex: "2147483647",
    display: "none",
    width: "min(360px, calc(100vw - 20px))"
  });

  (document.documentElement || document.body).appendChild(host);

  const shadow = host.attachShadow({ mode: "open" });

  shadow.innerHTML = `
    <style>
      * { box-sizing: border-box; }

      .panel {
        background: #fff;
        color: #202124;
        border: 1px solid #dadce0;
        border-radius: 12px;
        box-shadow: 0 5px 24px rgba(0,0,0,.20);
        font-family: Arial, sans-serif;
        overflow: hidden;
        max-height: 340px;
      }

      .header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 11px 13px;
        background: #f8f9fa;
        border-bottom: 1px solid #e5e7eb;
      }

      .brand {
        font-weight: 700;
        font-size: 14px;
      }

      .close {
        border: 0;
        background: transparent;
        font-size: 20px;
        cursor: pointer;
        color: #666;
      }

      .body {
        padding: 10px;
        max-height: 275px;
        overflow-y: auto;
      }

      .status {
        font-size: 13px;
        color: #555;
        padding: 7px;
      }

      .issue {
        padding: 10px;
        margin-bottom: 8px;
        border: 1px solid #e5e7eb;
        border-radius: 9px;
        background: #fff;
      }

      .type {
        font-size: 10px;
        text-transform: uppercase;
        font-weight: bold;
        color: #777;
        margin-bottom: 5px;
      }

      .message {
        font-size: 13px;
        line-height: 1.4;
        margin-bottom: 7px;
      }

      .wrong {
        color: #c66a00;
        text-decoration: underline;
        text-decoration-color: #e58a00;
        text-decoration-thickness: 2px;
        text-underline-offset: 3px;
        font-weight: bold;
      }

      .suggestion {
        font-size: 14px;
        font-weight: bold;
        color: #188038;
        margin: 9px 0;
        overflow-wrap: anywhere;
      }

      .apply {
        background: #1769e0;
        color: white;
        border: 0;
        border-radius: 6px;
        padding: 7px 12px;
        cursor: pointer;
        font-size: 12px;
        font-weight: bold;
      }

      .apply:hover {
        background: #0d55bd;
      }

      .footer {
        padding: 7px 12px;
        font-size: 10px;
        color: #888;
        border-top: 1px solid #eee;
      }
    </style>

    <div class="panel">
      <div class="header">
        <span class="brand">GrammarLens</span>
        <button class="close" title="Close">×</button>
      </div>
      <div class="body">
        <div class="status">Ready to check your writing.</div>
      </div>
      <div class="footer">Grammar and spelling assistant</div>
    </div>
  `;

  const body = shadow.querySelector(".body");

  shadow.querySelector(".close").addEventListener("click", () => {
    host.style.display = "none";
  });

  function isSupportedField(el) {
    if (!el || el === host || host.contains(el)) return false;

    if (el.tagName === "TEXTAREA") {
      return !el.disabled && !el.readOnly;
    }

    if (el.tagName === "INPUT") {
      return [
        "text", "search", "email", "url", "tel"
      ].includes((el.type || "text").toLowerCase())
        && !el.disabled && !el.readOnly;
    }

    return el.isContentEditable === true;
  }

  function getField(el) {
    if (!el) return null;
    if (isSupportedField(el)) return el;

    const editable = el.closest?.('[contenteditable="true"]');

    return editable && isSupportedField(editable)
      ? editable
      : null;
  }

  function getText(el) {
    if (!el) return "";
    return el.isContentEditable
      ? el.innerText || el.textContent || ""
      : el.value || "";
  }

  function showPanel(el) {
    if (!el || !el.isConnected) return;

    const rect = el.getBoundingClientRect();
    if (!rect.width || !rect.height) return;

    const width = Math.min(360, window.innerWidth - 20);
    const left = Math.max(
      10,
      Math.min(rect.left, window.innerWidth - width - 10)
    );

    host.style.width = width + "px";
    host.style.left = left + "px";
    host.style.display = "block";

    const panelHeight = Math.min(
      340,
      shadow.querySelector(".panel").offsetHeight || 180
    );

    let top = rect.bottom + 8;

    if (top + panelHeight > window.innerHeight - 10) {
      top = rect.top - panelHeight - 8;
    }

    host.style.top = Math.max(
      10,
      Math.min(top, window.innerHeight - panelHeight - 10)
    ) + "px";
  }

  function setStatus(message) {
    body.replaceChildren();

    const div = document.createElement("div");
    div.className = "status";
    div.textContent = message;

    body.appendChild(div);
  }

  function renderIssues(issues) {
    body.replaceChildren();

    const validIssues = issues
      .filter(issue =>
        Number.isInteger(issue.start) &&
        Number.isInteger(issue.end) &&
        issue.start >= 0 &&
        issue.end > issue.start &&
        typeof issue.suggestion === "string" &&
        issue.suggestion.length > 0
      )
      .sort((a, b) => a.start - b.start);

    if (!validIssues.length) {
      setStatus("No issues found. Your writing looks good!");
      showPanel(activeField);
      return;
    }

    validIssues.forEach(issue => {
      const card = document.createElement("div");
      card.className = "issue";

      const type = document.createElement("div");
      type.className = "type";
      type.textContent = issue.type || "Grammar";

      const message = document.createElement("div");
      message.className = "message";
      message.textContent = issue.message || "Suggested correction";

      const wrong = document.createElement("span");
      wrong.className = "wrong";
      wrong.textContent = issue.text || "Incorrect text";

      const suggestion = document.createElement("div");
      suggestion.className = "suggestion";
      suggestion.textContent = "Suggestion: " + issue.suggestion;

      const button = document.createElement("button");
      button.className = "apply";
      button.textContent = "Apply fix";

      button.addEventListener("click", () => applyFix(issue));

      card.append(type, message, wrong, suggestion, button);
      body.appendChild(card);
    });

    showPanel(activeField);
  }

  function dispatchInput(el) {
    try {
      el.dispatchEvent(new InputEvent("input", {
        bubbles: true,
        inputType: "insertReplacementText"
      }));
    } catch {
      el.dispatchEvent(new Event("input", { bubbles: true }));
    }

    el.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function applyFix(issue) {
    if (!activeField || !activeField.isConnected) return;

    const el = activeField;
    const text = getText(el);

    if (
      issue.start < 0 ||
      issue.end > text.length ||
      issue.start > issue.end
    ) {
      setStatus("Text changed. Please check again.");
      return;
    }

    const currentText = text.slice(issue.start, issue.end);

    if (issue.text && currentText !== issue.text) {
      setStatus("Text changed. Please check again.");
      return;
    }

    const updated =
      text.slice(0, issue.start) +
      issue.suggestion +
      text.slice(issue.end);

    if (el.isContentEditable) {
      el.textContent = updated;
    } else {
      el.value = updated;
    }

    dispatchInput(el);
    scheduleCheck(el);
  }

  async function checkField(el) {
    if (!el || !el.isConnected) return;

    const text = getText(el);

    if (!text.trim()) {
      currentIssues = [];
      host.style.display = "none";
      return;
    }

    if (text.length > MAX_LENGTH) {
      setStatus("Please keep text under 5,000 characters.");
      showPanel(el);
      return;
    }

    const thisRequest = ++requestId;

    activeField = el;
    setStatus("Checking your writing...");
    showPanel(el);

    try {
      const response = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
      });

      if (!response.ok) {
        throw new Error("API error " + response.status);
      }

      const data = await response.json();

      if (thisRequest !== requestId) return;
      if (activeField !== el) return;
      if (getText(el) !== text) return;

      currentIssues = Array.isArray(data.issues) ? data.issues : [];
      renderIssues(currentIssues);

    } catch (error) {
      if (thisRequest !== requestId) return;

      setStatus("GrammarLens could not connect. Please try again.");
      showPanel(el);
    }
  }

  function scheduleCheck(el) {
    activeField = el;
    clearTimeout(timer);

    timer = setTimeout(() => checkField(el), 900);
  }

  document.addEventListener("focusin", event => {
    const field = getField(event.target);
    if (!field) return;

    activeField = field;
    showPanel(field);
  }, true);

  document.addEventListener("input", event => {
    const field = getField(event.target);
    if (field) scheduleCheck(field);
  }, true);

  document.addEventListener("click", event => {
    const field = getField(event.target);
    if (field) activeField = field;
  }, true);

  document.addEventListener("focusout", event => {
    const field = getField(event.target);
    if (!field || field !== activeField) return;

    setTimeout(() => {
      if (!host.matches(":hover") && !shadow.activeElement) {
        host.style.display = "none";
      }
    }, 500);
  }, true);

  window.addEventListener("scroll", () => {
    if (host.style.display !== "none" && activeField) {
      showPanel(activeField);
    }
  }, true);

  window.addEventListener("resize", () => {
    if (host.style.display !== "none" && activeField) {
      showPanel(activeField);
    }
  });
})();
