# Project Report — WingedAnt: Image Steganography Lab

> Team: _Member 1, Member 2, Member 3_ · Course: Cybersecurity · Date: December 2026

## 1. Introduction
**Steganography** is the practice of hiding the *existence* of a message, while **cryptography** hides its *meaning*.
In 2012 the puzzle group **Cicada 3301** posted an innocent-looking image on the internet; data hidden inside it
started one of the most famous internet mysteries. Our project recreates this idea: a web application that
hides an encrypted message inside an ordinary PNG image and reveals it with the correct password.

## 2. LSB Steganography Theory
- A pixel has three channels (R, G, B), each 8 bits (0–255).
- We replace only the **least significant bit** of each channel: `11010110 → 11010111`.
- Change per channel ≤ 1/255 (≈ 0.4%) → invisible to the human eye.
- Capacity = `width × height × 3 / 8` bytes. A 1920×1080 image holds ≈ 777 KB.

## 3. System Design
_See [architecture.md](architecture.md) for diagrams, API and payload format._
- Layered: API → Service → Core; algorithms are plug-ins (registry pattern).
- Stateless: images are never stored on the server.

## 4. Cryptographic Design
- **AES-256-GCM** (authenticated encryption): confidentiality + integrity; a wrong password is detected.
- **PBKDF2-HMAC-SHA256**, 200,000 iterations, 16-byte random salt → slows brute-force attacks.
- Random 12-byte nonce for every message → same message + same password gives a different image each time.
- **Caesar** cipher included for educational comparison (only 25 possible keys → broken instantly).

## 5. Security Considerations
| Threat | Mitigation |
|---|---|
| Attacker extracts LSB bits | Data is AES-encrypted — looks random without the password |
| Password brute force | PBKDF2 with high iteration count |
| Tampered image | GCM authentication tag rejects modified data |
| Huge upload / decompression bomb | `MAX_CONTENT_LENGTH` + `MAX_IMAGE_PIXELS` limits |
| Fake file extension | File verified by Pillow decoder, not by extension |
| Data leakage on server | In-memory processing, passwords/messages never logged |

## 6. Testing
29 automated tests (pytest): payload codec, LSB round-trip, capacity limit, AES/Caesar vectors,
wrong password, JPEG destruction, invalid uploads, X-Ray endpoints.

## 7. Limitations
- **Lossy formats**: saving the result as JPEG/WebP or sending through apps that recompress images
  (Facebook, Messenger, Telegram "photo" mode) destroys the hidden data.
- **Steganalysis**: statistical attacks (chi-square, RS analysis) can detect sequential LSB embedding.
- Data is written sequentially from the top-left; the X-Ray LSB plane can reveal the embedded region.

## 8. Future Work
- Password-seeded **random pixel order** to resist steganalysis.
- DCT-domain steganography that survives JPEG compression.
- Hide files (PDF, ZIP) and audio (WAV) steganography.
- Built-in steganalysis detector (chi-square test).

## 9. Conclusion
_Write 3–4 sentences summarizing what you built and learned._

## References
1. Cicada 3301 — https://en.wikipedia.org/wiki/Cicada_3301
2. NIST SP 800-38D — Galois/Counter Mode (GCM)
3. NIST SP 800-132 — Password-Based Key Derivation
4. Pillow documentation — https://pillow.readthedocs.io
