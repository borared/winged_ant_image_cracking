/* Shared UI helpers: tabs, dropzones, toasts, typewriter. */
const UI = (() => {
  function toast(message, type = "info", ms = 4500) {
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    document.getElementById("toasts").appendChild(el);
    setTimeout(() => el.remove(), ms);
  }

  /** Wire a <label class="dropzone"> + hidden file input. Calls onFile(file). */
  function dropzone(zoneId, inputId, previewId, onFile) {
    const zone = document.getElementById(zoneId);
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    let current = null;

    const set = (file) => {
      if (!file) return;
      if (!file.type.startsWith("image/")) { toast("Please choose an image file.", "error"); return; }
      current = file;
      if (preview.src) URL.revokeObjectURL(preview.src);
      preview.src = URL.createObjectURL(file);
      preview.hidden = false;
      zone.classList.add("has-image");
      onFile && onFile(file);
    };

    input.addEventListener("change", () => set(input.files[0]));
    ["dragenter", "dragover"].forEach((ev) => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.add("drag"); }));
    ["dragleave", "drop"].forEach((ev) => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.remove("drag"); }));
    zone.addEventListener("drop", (e) => set(e.dataTransfer.files[0]));

    return { get file() { return current; } };
  }

  async function busy(button, label, fn) {
    const original = button.textContent;
    button.disabled = true;
    button.textContent = label;
    try { return await fn(); }
    catch (err) { toast(err.message, "error"); }
    finally { button.disabled = false; button.textContent = original; }
  }

  function typewriter(el, text, speed = 18) {
    el.textContent = "";
    let i = 0;
    clearInterval(el._tw);
    el._tw = setInterval(() => {
      el.textContent += text.slice(i, i + 2);
      i += 2;
      if (i >= text.length) clearInterval(el._tw);
    }, speed);
  }

  function initTabs() {
    document.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t === tab));
        document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${tab.dataset.tab}`));
      });
    });
  }

  /** Eye buttons that switch a password field between hidden and visible. */
  function initPasswordToggles() {
    document.querySelectorAll(".pw-toggle").forEach((btn) => {
      const input = btn.parentElement.querySelector("input");
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        const show = input.type === "password";
        input.type = show ? "text" : "password";
        const label = show ? "Hide password" : "Show password";
        btn.setAttribute("aria-pressed", String(show));
        btn.setAttribute("aria-label", label);
        btn.title = label;
        input.focus();
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTabs();
    initPasswordToggles();
    const tag = document.getElementById("tagline");
    if (tag) typewriter(tag, tag.textContent, 40);
  });

  return { toast, dropzone, busy, typewriter };
})();
