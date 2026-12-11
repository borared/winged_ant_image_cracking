/* Shared UI helpers: tabs, dropzones, toasts, typewriter. */
const UI = (() => {
  function toast(message, type = "info", ms = 4500) {
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    document.getElementById("toasts").appendChild(el);
    setTimeout(() => el.remove(), ms);
  }

  const ext = (file) => (file.name.split(".").pop() || "").toLowerCase();
  const isSvg = (file) => file.type === "image/svg+xml" || ext(file) === "svg";
  const isHeic = (file) => /^image\/hei[cf]/.test(file.type) || ["heic", "heif"].includes(ext(file));
  const isImage = (file) => file.type.startsWith("image/") || isHeic(file) || isSvg(file);

  /** SVG is vector art: draw it onto a canvas and upload the result as a PNG bitmap. */
  async function svgToPng(file) {
    const url = URL.createObjectURL(file);
    try {
      const img = await new Promise((resolve, reject) => {
        const el = new Image();
        el.onload = () => resolve(el);
        el.onerror = () => reject(new Error("Could not read this SVG file."));
        el.src = url;
      });
      // SVGs without a fixed size report 0 or a tiny default; give them a usable canvas.
      let w = img.naturalWidth || 1024, h = img.naturalHeight || 1024;
      const scale = Math.max(1, 1024 / Math.max(w, h));
      w = Math.round(w * scale); h = Math.round(h * scale);
      const canvas = Object.assign(document.createElement("canvas"), { width: w, height: h });
      canvas.getContext("2d").drawImage(img, 0, 0, w, h);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
      return new File([blob], file.name.replace(/\.svg$/i, "") + ".png", { type: "image/png" });
    } finally { URL.revokeObjectURL(url); }
  }

  /** Wire a <label class="dropzone"> + hidden file input. Calls onFile(file). */
  function dropzone(zoneId, inputId, previewId, onFile) {
    const zone = document.getElementById(zoneId);
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    const text = zone.querySelector(".dz-text");
    const originalText = text.innerHTML;
    let current = null;

    // Browsers other than Safari can't draw HEIC: show the file name instead of a broken image.
    preview.addEventListener("error", () => {
      if (!current) return;
      preview.hidden = true;
      zone.classList.remove("has-image");
      text.innerHTML = `${current.name}<br><small>loaded · preview not supported by this browser</small>`;
    });

    const set = async (file) => {
      if (!file) return;
      if (!isImage(file)) { toast("Please choose an image file.", "error"); return; }
      if (isSvg(file)) {
        try { file = await svgToPng(file); toast("SVG converted to PNG for hiding.", "info"); }
        catch (err) { toast(err.message, "error"); return; }
      }
      current = file;
      text.innerHTML = originalText;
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
