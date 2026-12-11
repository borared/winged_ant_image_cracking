# 🕵️ WingedAnt — Image Steganography Lab

Hide encrypted secret messages inside ordinary PNG images — inspired by the **Cicada 3301** puzzle.

**Features:** LSB steganography · AES-256-GCM encryption · Caesar puzzle mode · capacity meter · X-Ray (LSB plane & diff heatmap) · green-on-black hacker UI with binary rain.

## Quick start (Windows / PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python run.py                       # http://127.0.0.1:5000
```

Run tests:
```powershell
python -m pytest -q
```

Generate the demo puzzle (password `3301`):
```powershell
python demo\make_puzzle.py
```

Production server:
```powershell
python wsgi.py                      # waitress on :8000  (Linux: gunicorn -w 4 wsgi:app)
```

## Project structure
```text
app/
  core/          # pure algorithms (no Flask): payload, stego/, crypto/, analysis/
  services/      # orchestration: image_service, stego_service
  api/           # /api/v1 JSON endpoints + error handlers
  web/           # page routes
  templates/     # Jinja2 (base, index, partials/)
  static/        # css/, js/ (api.js, ui.js, hide.js, reveal.js, xray.js)
tests/           # pytest suite
demo/            # presentation assets + demo script
docs/            # architecture.md, report.md
```

## Team ownership
| Member | Owns |
|---|---|
| P1 — Core / Crypto | `app/core/**`, core tests |
| P2 — Backend + UI | `app/api`, `app/services`, `app/web`, `templates`, `static` |
| P3 — X-Ray, QA, Presentation | `app/core/analysis`, `tests/test_api.py`, `demo/`, `docs/` |

See [docs/architecture.md](docs/architecture.md) to add new ciphers or engines.

> ⚠️ Always share the result as a **PNG file** (send as "file/document"). JPEG compression destroys the hidden message.
