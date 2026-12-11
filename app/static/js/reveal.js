/* REVEAL tab (auto-handles Text or File results) */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const ICONS = { ".pdf": "📄", ".docx": "📝", ".xlsx": "📊", ".txt": "🗒️" };
  const fmtBytes = (n) => (n >= 1048576 ? `${(n / 1048576).toFixed(2)} MB` : n >= 1024 ? `${(n / 1024).toFixed(1)} KB` : `${n} B`);
  const labels = { "aes-gcm": "AES-256-GCM", caesar: "CAESAR", none: "PLAINTEXT" };
  let lastUrl = null;

  const hideOutputs = () => {
    $("reveal-output").hidden = true;
    $("reveal-file-card").hidden = true;
    $("reveal-txt-preview").hidden = true;
  };

  const drop = UI.dropzone("reveal-drop", "reveal-file", "reveal-preview", hideOutputs);

  $("reveal-form").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!drop.file) return UI.toast("Choose an image first.", "error");

    UI.busy($("reveal-btn"), "Decrypting…", async () => {
      hideOutputs();
      const res = await API.reveal({ image: drop.file, password: $("reveal-password").value });

      if (res.kind === "file") {
        const { meta, blob } = res;
        if (lastUrl) URL.revokeObjectURL(lastUrl);
        lastUrl = URL.createObjectURL(blob);

        const ext = meta.filename.slice(meta.filename.lastIndexOf(".")).toLowerCase();
        $("reveal-file-cipher").textContent = `> FILE FOUND · ${labels[meta.cipher] || meta.cipher}`;
        $("reveal-file-icon").textContent = ICONS[ext] || "📎";
        $("reveal-file-name").textContent = meta.filename;
        $("reveal-file-size").textContent = fmtBytes(meta.size);
        $("reveal-file-sha").textContent = meta.sha256;

        const dl = $("reveal-file-dl");
        dl.href = lastUrl;
        dl.download = meta.filename;
        $("reveal-file-card").hidden = false;

        if (ext === ".txt" && meta.size <= 100_000) {
          $("reveal-txt-preview").textContent = await blob.text();
          $("reveal-txt-preview").hidden = false;
        }
        return;
      }

      $("reveal-output").hidden = false;
      $("reveal-cipher").textContent = `> MESSAGE FOUND · ${labels[res.cipher] || res.cipher}`;
      UI.typewriter($("reveal-text"), res.message);
    });
  });
});
