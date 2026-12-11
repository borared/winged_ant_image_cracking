# 🎭 Demo Script (5 minutes)

Generate the puzzle images first:
```powershell
.\.venv\Scripts\python.exe demo\make_puzzle.py            # password: 3301
```

| Step | Who | What to do | What to say |
|---|---|---|---|
| 1. Hook (30s) | P3 | Show `puzzle_stego.png` full screen on slide 1 | "In 2012, an anonymous group posted an image like this. Do you see anything hidden?" |
| 2. Reveal (45s) | P1 | REVEAL tab → drop `puzzle_stego.png` → password `3301` | "Inside the pixels, there was a secret message." |
| 3. Interactive (90s) | P2 | Ask a classmate for a secret sentence → HIDE tab → any photo → AES → download | "Original vs secret — identical to your eyes." |
| 4. X-Ray (60s) | P3 | X-RAY tab → stego + original → Scan | "Only the last bit changed. Here is every modified pixel in red." |
| 5. Security lessons (60s) | P1 | Reveal with a wrong password → rejected. Reveal a JPEG copy → destroyed | "AES-GCM detects wrong keys. JPEG compression kills LSB data — that's why we use PNG." |
| 6. Close (15s) | All | | "Hidden in plain sight. Thank you." |

**Backup plan:** keep `puzzle_stego.png` + a pre-made stego photo on a USB stick in case Wi-Fi/laptop fails.
