/* HIDE tab (Text + File modes) */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const message = $("hide-message");
  const cipher = $("hide-cipher");
  const password = $("hide-password");
  const passLabel = $("hide-pass-label");
  let cap = null;
  let mode = "text";
  let secretFile = null;

  const ICONS = { ".pdf": "📄", ".docx": "📝", ".xlsx": "📊", ".txt": "🗒️" };
  const fmtBytes = (n) => (n >= 1048576 ? `${(n / 1048576).toFixed(2)} MB` : n >= 1024 ? `${(n / 1024).toFixed(1)} KB` : `${n} B`);

  const drop = UI.dropzone("hide-drop", "hide-file", "hide-preview", async (file) => {
    $("hide-result").hidden = true;
    try {
      cap = await API.capacity(file);
      $("hide-capacity").hidden = false;
      $("cap-max").textContent = cap.max_bytes.toLocaleString();
      $("cap-dim").textContent = `${cap.width}×${cap.height}px`;
      if (cap.warning) UI.toast(cap.warning, "warn", 7000);
      updateMeter();
    } catch (err) { UI.toast(err.message, "error"); }
  });

  // Secret document dropzone
  const docZone = $("secret-file-drop");
  const docInput = $("secret-file-input");
  const setSecretFile = (file) => {
    if (!file) return;
    secretFile = file;
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    $("secret-file-icon").textContent = ICONS[ext] || "📎";
    $("secret-file-name").textContent = file.name;
    $("secret-file-size").textContent = fmtBytes(file.size);
    $("secret-file-prompt").hidden = true;
    $("secret-file-chip").hidden = false;
    updateMeter();
  };
  docInput.addEventListener("change", () => setSecretFile(docInput.files[0]));
  ["dragenter", "dragover"].forEach((ev) => docZone.addEventListener(ev, (e) => { e.preventDefault(); docZone.classList.add("drag"); }));
  ["dragleave", "drop"].forEach((ev) => docZone.addEventListener(ev, (e) => { e.preventDefault(); docZone.classList.remove("drag"); }));
  docZone.addEventListener("drop", (e) => setSecretFile(e.dataTransfer.files[0]));

  // Mode toggle
  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      mode = btn.dataset.mode;
      document.querySelectorAll(".mode-btn").forEach((b) => b.classList.toggle("active", b === btn));
      $("hide-text-wrap").hidden = mode !== "text";
      $("hide-file-wrap").hidden = mode !== "file";
      // Disable text-only ciphers (e.g. Caesar) in file mode
      Array.from(cipher.options).forEach((opt) => {
        opt.disabled = mode === "file" && opt.dataset.binary === "0";
      });
      if (cipher.selectedOptions[0].disabled) cipher.value = "aes-gcm";
      updateCipher();
    });
  });

  function updateMeter() {
    if (!cap) return;
    const isAes = cipher.value === "aes-gcm";
    const baseSize = mode === "file"
      ? (secretFile ? secretFile.size : 0)
      : new TextEncoder().encode(message.value).length;
    const overhead = (isAes ? cap.aes_overhead : 0) + (baseSize ? (cap.envelope_overhead || 0) : 0);
    const used = baseSize + overhead;
    const pct = Math.min(100, (used / Math.max(cap.max_bytes, 1)) * 100);
    $("cap-used").textContent = used.toLocaleString();
    $("cap-fill").style.width = `${pct}%`;
    const over = used > cap.max_bytes;
    $("cap-fill").classList.toggle("over", over);
    const hint = $("cap-hint");
    if (over) {
      const neededPixels = Math.ceil((used * 8) / 3);
      const side = Math.ceil(Math.sqrt(neededPixels));
      hint.textContent = `Too large for this image. Use a cover image at least ~${side}×${side}px.`;
      hint.hidden = false;
    } else {
      hint.hidden = true;
    }
  }

  function updateCipher() {
    const opt = cipher.selectedOptions[0];
    const needs = opt.dataset.needsPass === "1";
    passLabel.hidden = !needs;
    const isCaesar = cipher.value === "caesar";
    passLabel.firstChild.textContent = isCaesar ? "Shift key (number)" : "Password";
    password.type = isCaesar ? "number" : "password";
    password.placeholder = isCaesar ? "3" : "••••••••";
    updateMeter();
  }

  // TIFF output and HEIC input can't be drawn by most browsers: hide that side of the comparison.
  ["hide-orig-img", "hide-stego-img"].forEach((id) => {
    const img = $(id);
    img.addEventListener("error", () => { img.closest("figure").hidden = true; });
    img.addEventListener("load", () => { img.closest("figure").hidden = false; });
  });

  message.addEventListener("input", updateMeter);
  cipher.addEventListener("change", updateCipher);
  updateCipher();

  $("hide-form").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!drop.file) return UI.toast("Choose a cover image first.", "error");
    if (mode === "text" && !message.value) return UI.toast("Write a secret message.", "error");
    if (mode === "file" && !secretFile) return UI.toast("Choose a document to hide.", "error");

    UI.busy($("hide-btn"), "Encrypting…", async () => {
      const { blob, meta } = await API.hide({
        image: drop.file,
        message: mode === "text" ? message.value : null,
        file: mode === "file" ? secretFile : null,
        cipher: cipher.value,
        password: passLabel.hidden ? null : password.value,
        format: $("hide-format").value,
      });
      const filename = meta.filename || "wingedant_secret.png";
      const url = URL.createObjectURL(blob);
      const a = Object.assign(document.createElement("a"), { href: url, download: filename });
      a.click();
      $("hide-orig-img").src = $("hide-preview").src;
      $("hide-stego-img").src = url;
      $("hide-result").hidden = false;
      UI.toast(`Secret hidden. Downloaded ${filename}`, "info");
      if (meta.warning) UI.toast(meta.warning, "warn", 7000);
    });
  });
});
