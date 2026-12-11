/* X-RAY tab */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const stego = UI.dropzone("xray-drop", "xray-file", "xray-preview");
  const original = UI.dropzone("xray-orig-drop", "xray-orig-file", "xray-orig-preview");

  $("xray-form").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!stego.file) return UI.toast("Choose the stego image first.", "error");

    UI.busy($("xray-btn"), "Scanning…", async () => {
      const { blob, meta } = await API.xray({ image: stego.file, original: original.file });
      $("xray-img").src = URL.createObjectURL(blob);
      $("xray-result").hidden = false;
      $("xray-meta").textContent = meta.mode === "diff"
        ? `${meta.changed_pixels.toLocaleString()} of ${meta.total_pixels.toLocaleString()} pixels changed (${meta.changed_percent}%) — highlighted in red.`
        : "LSB plane: white = bit 1, black = bit 0. Hidden data appears as uniform noise starting at the top rows.";
    });
  });
});
