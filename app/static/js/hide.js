/* HIDE tab */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const message = $("hide-message");
  const cipher = $("hide-cipher");
  const password = $("hide-password");
  const passLabel = $("hide-pass-label");
  let cap = null;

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

  function updateMeter() {
    if (!cap) return;
    const isAes = cipher.value === "aes-gcm";
    const used = new TextEncoder().encode(message.value).length + (isAes ? cap.aes_overhead : 0);
    const pct = Math.min(100, (used / Math.max(cap.max_bytes, 1)) * 100);
    $("cap-used").textContent = used.toLocaleString();
    $("cap-fill").style.width = `${pct}%`;
    $("cap-fill").classList.toggle("over", used > cap.max_bytes);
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
    if (!message.value) return UI.toast("Write a secret message.", "error");

    UI.busy($("hide-btn"), "Encrypting…", async () => {
      const { blob, meta } = await API.hide({
        image: drop.file,
        message: message.value,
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
