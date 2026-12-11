# Architecture

```mermaid
flowchart LR
    UI["Browser (HTML/CSS/JS)"] -->|multipart| API["app/api (Blueprint /api/v1)"]
    API --> SVC["app/services"]
    SVC --> STEGO["core/stego (registry: lsb)"]
    SVC --> CRYPTO["core/crypto (registry: aes-gcm, caesar, none)"]
    SVC --> PAYLOAD["core/payload"]
    SVC --> XRAY["core/analysis/xray"]
```

## Layers
| Layer | Folder | Rule |
|---|---|---|
| HTTP | `app/api`, `app/web` | Parse requests, format responses. No algorithms. |
| Service | `app/services` | Orchestrate core modules. No Flask request objects. |
| Core | `app/core` | Pure Python + Pillow. No Flask imports. Fully unit-tested. |

## Extending
**New cipher** → create `app/core/crypto/my_cipher.py`:
```python
@register_cipher
class MyCipher(Cipher):
    id = 3            # unique, stored in the image header
    name = "my-cipher"
    label = "My Cipher"
    def encrypt(self, data, password): ...
    def decrypt(self, data, password): ...
```
then add it to the import line at the bottom of `app/core/crypto/__init__.py`. It appears in the UI automatically.

**New stego engine** → same idea in `app/core/stego/` with `@register_engine`.

## Payload format
```
| "WGANT" (5B) | VERSION (1B) | CIPHER_ID (1B) | LENGTH uint32 BE (4B) | DATA |
AES-GCM DATA = salt(16) | iterations(4) | nonce(12) | ciphertext | tag(16)
```

## API
| Method | Endpoint | Form fields | Response |
|---|---|---|---|
| GET | `/api/v1/health` | – | `{"status":"ok"}` |
| GET | `/api/v1/algorithms` | – | engines + ciphers |
| POST | `/api/v1/capacity` | `image` | `{max_bytes, width, height, aes_overhead, warning}` |
| POST | `/api/v1/hide` | `image, message, cipher, password?` | PNG download (+ `X-WingedAnt-Meta` header) |
| POST | `/api/v1/reveal` | `image, password?` | `{message, cipher}` |
| POST | `/api/v1/xray` | `image, original?` | PNG (+ `X-WingedAnt-Meta` header) |

Errors: `{"error": {"code": "...", "message": "..."}}` — codes: `VALIDATION_ERROR` 400, `INVALID_PASSWORD` 401,
`CAPACITY_EXCEEDED`/`FILE_TOO_LARGE` 413, `INVALID_IMAGE` 415, `NO_HIDDEN_DATA`/`CORRUPTED_PAYLOAD` 422.

## Scaling
- Stateless, in-memory processing → run N workers (`gunicorn -w 4 wsgi:app` / `waitress threads=8`) behind Nginx.
- Heavy images → offload to Celery + Redis.
- Add Flask-Limiter for rate limiting, Docker for deployment.
