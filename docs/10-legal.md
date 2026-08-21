# 10 — Distribution & Legal (ship the patch, never the ROM)

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
Incorporates `PATCH_README.md`.*

## The copyright posture

The assembled DiKon v5f ROM image is **93.7% unmodified Kodak code** — 30,705 of 32,768
bytes are byte-identical to the original Kodak firmware (plain v5: 94.4%, 30,945 bytes).
Eastman Kodak holds the copyright on that code, so **redistributing the assembled image is not
something RND2 Labs can do.**

The DiKon v5f changes are **2,063 bytes (6.3%)**: five small patch sites plus the code blob
and self-test text at 0x2800–0x3018 (plain v5: 1,823 bytes, 5.6%). The **IPS patch contains only that RND2 Labs code and the offsets where it
belongs** — none of Kodak's code — so the patch itself is freely distributable.

**The rule: distribute the `.ips` patch(es) + `apply_patch.py`. Never the full ROM.** The end user
supplies their own stock ROM dump (read from their own printer's 27C256 with any EPROM
programmer — modifying firmware for hardware you own) and applies the patch locally.

*(The IPS records incidentally carry a few bytes of unchanged stock filler where 1–8-byte
gaps sit inside modified regions — merging is smaller than emitting extra records. That is
noise, not Kodak code sections.)*

## What ships

| File | Purpose |
|---|---|
| **`d150_dikon_v5f.ips`** | **The DiKon v5f patch (recommended)** — v5 print path + v5u self-test fix + DiKon banner — 2,126 bytes, 5 records, standard IPS format (RND2 bytes only) |
| `d150_m7v5.ips` | The plain-v5 patch — 1,879 bytes, 4 records (RND2 bytes only) |
| `d150_m7v5t.ips` | The old v5t patch — **superseded by v5f** — 2,100 bytes, 5 records (RND2 bytes only) |
| `apply_patch.py` | Self-contained applier/verifier (Python 3, no dependencies) |

### The IPS patch records (v5f)
| Offset | Length | What |
|---|---|---|
| 0x0609 | 4 | patch site — `JMP THR` (enqueue-side throttle hook) |
| 0x0644 | 4 | patch site — `JMP DTHR` (dequeue-side throttle hook) |
| 0x075F | 2 | self-test TEXT-stream repoint operand (`20 08` → `29 2F`) |
| 0x1974 | 10 | three merged dispatch-word edits (ESC& / ESC( → SWALLOW, ESC* → M7STAR) |
| 0x2800 | 2,073 | the code blob (0x2800–0x2F28) + the DiKon self-test text stream (0x2F29–0x3018) |

*(The plain-v5 patch has 4 records — no 0x075F repoint — and a 1,833-byte blob record.)*

## How to apply

**Recommended — the included script (verifies everything):**
```
python apply_patch.py diconix-150-rom.bin              # DiKon v5f (default, recommended)
python apply_patch.py diconix-150-rom.bin --target v5  # plain v5, stock self-test page
```
It checks the stock MD5, applies the patch, verifies the output MD5s, and writes both a
32 KB image (27C256) and the 64 KB doubled image (W27C512/27C512) for the chosen target. It
**refuses to write anything if any checksum is wrong.**

**Alternative — any standard IPS tool** (Flips, Lunar IPS, `ips.py`, web patchers) applied to
your 32 KB stock dump. Then verify the MD5 yourself — generic tools don't know the expected
checksums.

## MD5 reference table

| Image | Size | MD5 |
|---|---|---|
| **Stock** Diconix 150 ROM (27C256) | 32,768 | `a258fa60ac1611b885fd32aad2dd2b58` |
| **v5f (DiKon), 32 KB (27C256)** | 32,768 | `494313a16fe9471c500376534f2a86f3` |
| **v5f (DiKon), 64 KB doubled (recommended burn)** | 65,536 | `b6d232bc93f8ce8ddb755a38d0553afc` |
| v5 firmware, 32 KB (27C256) | 32,768 | `fe9215abec1f8c4f4f407867302fa898` |
| v5 firmware, 64 KB doubled (W27C512) | 65,536 | `2f2a10f449f522df2500effe616f5f67` |
| v5t (superseded), 32 KB | 32,768 | `0f5b5b97c71da971344171f2099df137` |
| v5t (superseded), 64 KB doubled | 65,536 | `e90ae2cfd7180c96ed15003a5f794868` |
| `d150_dikon_v5f.ips` (patch) | 2,126 | `7904472cf85fcb17cca5de5b8ab2622d` |
| `d150_m7v5.ips` (patch) | 1,879 | `b386f7bc3b7409668f4c8d0f171d29f0` |
| `d150_m7v5t.ips` (patch) | 2,100 | `faa791217086ea6bb827580111b0b820` |

Windows: `Get-FileHash -Algorithm MD5 <file>` · Linux/macOS: `md5sum <file>` / `md5 <file>`.

*DiKon firmware, patch tooling, and this documentation: © 2026 RND2 Labs (TheRND2,
thernd2.com/diconix). The patch modifies firmware for hardware you own; the original ROM
contents remain © Eastman Kodak Company and are **not** included in this package or the patch.*
