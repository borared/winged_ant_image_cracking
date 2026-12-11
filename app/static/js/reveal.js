/* REVEAL tab */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const drop = UI.dropzone("reveal-drop", "reveal-file", "reveal-preview", () => { $("reveal-output").hidden = true; });

  const labels = { "aes-gcm": "AES-256-GCM", caesar: "CAESAR", none: "PLAINTEXT" };

  $("reveal-form").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!drop.file) return UI.toast("Choose an image first.", "error");

    UI.busy($("reveal-btn"), "Decrypting…", async () => {
      const res = await API.reveal({ image: drop.file, password: $("reveal-password").value });
      $("reveal-output").hidden = false;
      $("reveal-cipher").textContent = `> MESSAGE FOUND · ${labels[res.cipher] || res.cipher}`;
      UI.typewriter($("reveal-text"), res.message);
    });
  });
});
