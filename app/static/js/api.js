/* Centralized API client. All network calls go through here. */
const API = (() => {
  const BASE = "/api/v1";

  async function request(path, formData, expect = "json") {
    const res = await fetch(BASE + path, { method: "POST", body: formData });
    if (!res.ok) {
      let msg = `Request failed (${res.status})`;
      try { msg = (await res.json()).error.message; } catch (_) { /* non-JSON */ }
      throw new Error(msg);
    }
    const metaHeader = res.headers.get("X-WingedAnt-Meta");
    const meta = metaHeader ? JSON.parse(metaHeader) : {};
    if (expect === "blob") return { blob: await res.blob(), meta };
    if (expect === "auto") {
      const ct = res.headers.get("Content-Type") || "";
      if (ct.includes("application/json")) return res.json();
      return { kind: "file", blob: await res.blob(), meta };
    }
    return res.json();
  }

  const fd = (obj) => {
    const f = new FormData();
    Object.entries(obj).forEach(([k, v]) => { if (v !== undefined && v !== null) f.append(k, v); });
    return f;
  };

  return {
    capacity: (image) => request("/capacity", fd({ image })),
    hide: ({ image, message, file, cipher, password, format }) =>
      request("/hide", fd({ image, message, file, cipher, password, format }), "blob"),
    reveal: ({ image, password }) => request("/reveal", fd({ image, password }), "auto"),
    xray: ({ image, original }) => request("/xray", fd({ image, original }), "blob"),
  };
})();
