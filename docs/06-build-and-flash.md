# 06 — Build, Emulate & Flash

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).*

## Building the firmware

The firmware is assembled by a **self-contained Python builder** — one script per version
(`build_m7dikon_v5f.py` for the shipping DiKon v5f image; `build_m7v5.py`, and `build_m7v5t.py`
for the older images). No external assembler is
needed; the builder hand-assembles the uPD78C10 blob and applies the patch sites.

What a build script does:
1. **Reads the stock ROM** (`diconix-150-rom.bin`, 32,768 B, MD5
   `a258fa60ac1611b885fd32aad2dd2b58`) and **asserts every stock byte** it is about to touch
   before patching — the build **aborts** if any assertion fails. Sites checked include the
   dispatch words, the enqueue/consume tails, and the untouched anchors (0x1970 ESC`$`,
   0x05EF, 0x222E, the 0x195D/0x1960 resync entry).
2. **Emits the blob** into reclaimed font space at 0x2800 (v5: 0x2800–0x2F28, 1833 B;
   asserted `< 0x3000`), with every label resolved inside the blob window.
3. **Applies the 5 patch sites** (see doc 07): `JMP THR` @0x0609, `JMP DTHR` @0x0644, and the
   three dispatch words @0x1974/0x1978/0x197C (ESC& / ESC( → SWALLOW, ESC* → M7STAR).
4. **Runs sanity guards**: column-buffer window arithmetic (COLSA/COLSB/COLSEND), no low-block
   var ≥0xCD08, walk-back == emit size, `THRESH + walkback ≤ 2816 − margin`, blob < 0x3000.
5. **Writes two images**: `d150_m7v5.bin` (32 KB, for a 27C256) and
   `d150_m7v5_W27C512.bin` (64 KB = the 32 KB image **doubled**, for a W27C512/27C512), and
   verifies both halves of the 64 KB image are MD5-identical to each other and to the 32 KB image.

`build_m7v5t.py` = `build_m7v5.py` + a **data-only** patch that relocates the self-test TEXT
stream into the free ROM window after the blob (0x2F29–0x2FFE) and repoints one operand
(`0x075F–0x0760`: `20 08` → `29 2F`). Every v5 **code** byte is byte-identical; only the test
page text changes.

`build_m7dikon_v5f.py` (shipping) = the v5u builder + the **DiKon banner** self-test stream in
an extended text window **0x2F29–0x3018** (0x3000–0x30FF verified free by the same dasm-scan +
runtime read-watch method as the original window). It additionally **asserts the double-wide
budget** (DW run ≤ 7 glyphs, attribute balance, title extent + 31 ≤ 0xCCFF) and is validated by
the strict dot-cell rig (`main_dikon_selftest.cpp`) — any render write at or above 0xCD00 fails
the build's validation run. Print path is byte-identical to v5/v5u (regression-proven).

## The emulator / validation rig — `dico_audit2`

Validation was done on an **unstubbed** uPD7810 emulator (MAME core) driven by
`main_audit2.cpp` (binaries `dico_audit2`, `dico_audit2_v4b`), **not** on a mocked byte
injector. This matters: the stubbed early rigs are exactly what hid the v3d leading-CR wedge.

What the rig runs for real:
- **Every byte** flows through the real stock per-byte processor 0x0B3E → classifier 0x0B9E →
  control table 0x191B/0x1928 → ESC dispatch 0x1950/0x1960 → the M7 hooks in situ.
- The **stock ESC L (0x1E1C/0x1F1A), ESC J (0x1BAE), CR (0x1B48)** and the **print machine
  (0x0C64/0x0CE3, park/resume VV:70/0x0CA4)** all execute; ESC L consumes its `n1+n2×256`
  data bytes through the real getbyte 0x2029 → dequeue 0x0624 → the DTHR hook, per byte.
- **Host handshake modeled exactly:** the next byte is presented only after a PC0 low→high
  ACK pulse **with VV:C8 clear** — so the occupancy throttle is genuinely exercised (an
  ACK issued while C8 is set is a counted violation).
- **Electromechanical shims only** (there is no motor/sensor hardware to model): fast-forward
  the delay spin at 0x1915; break the VV:57 wait at 0x1A3D; an **engine-busy window** — when
  PC hits the carriage kick (0x0D35/0x0D44) or feed (0x1B8E), set `VV:A6.80` for `ENGPOLLS`
  steps then clear it (models the motion-completion ISR the sim lacks). ADC forced 0xE0, ports read 0xFF.

Instrumentation asserts, **per EMIT**: first byte is `0x1B` (or `0x0D` for a blank trimmed
pass), walked-back distance == bytes written == the firmware's own TOTB, `8 ≤ size ≤ 2360`,
end RWPL == old RP, and `occ@EMIT + size ≤ 2816`. It also tracks the C8 timeline, ring-pointer
sanity every step, and dumps a park/pend/resume/glyph event stream for first-divergence diffing.

**How validation was run:** each firmware × the real captures (`deskjet500-word.prn`,
`Deskjet500-Win11-OG.prn`, `test-deskjet500.prn`, the Gutenprint `gp_dj500*.prn` streams) ×
`ENGPOLLS ∈ {200, 2000, 20000}` × **RAM power-on patterns {0x00, 0xFF, 0xAA, random}**. Result
across all: full consumption, ring drained, 0 bad-ACKs, C8 balanced→0, 0 walk-back violations.
**RAM patterns are bit-identical** — uninitialized power-on RAM is definitively ruled out as a
factor. (`e200` is the authoritative full-fidelity regime; the `e2000` mid-regime's end-of-job
"SUBHANG" and park pessimism are documented rig-model artifacts, not firmware behavior — the
sim's busy-window expiry can't run the firmware's completion dispatch.)

## Discrimination / bench jobs

Small `.prn` jobs that print in seconds on metal, to tell a good burn from a bad one fast:
- `diconix_tiny_1band.prn` / `_fw.prn` — `AB<CR>`, then one striped band (F0/0F). One EMIT.
- `diconix_tiny_3band.prn` / `_fw.prn` — 3 back-to-back bands; exercises the **band-boundary
  park window** that was the v3d killer. Good burn = "AB" + 3 clean striped bands; a v3d/v3e
  chip = garbled stripes + junk text.

## Flashing

1. **Read your own stock ROM** first (27C256, 32 KB) with any EPROM programmer; confirm MD5
   `a258fa60ac1611b885fd32aad2dd2b58`. Keep it — you supply it to `apply_patch.py`.
2. **Produce the image.** `python apply_patch.py diconix-150-rom.bin` → `d150_dikon_v5f.bin`
   (32 KB) and `d150_dikon_v5f_W27C512.bin` (64 KB doubled). Or use the prebuilt burn image
   `d150_dikon_v5f_64K_W27C512.bin` shipped in this package.
3. **Burn.**
   - **27C256** (stock size): burn the 32 KB image directly.
   - **W27C512 / 27C512** (recommended — cheap, EEPROM, no board mod): burn the **64 KB doubled**
     image. The socket straps A15/Vpp so **both halves must be identical**; a half-select fault
     runs stock-looking code with mod vectors = the "eats the job silently" phantom.
4. **Verify after burn:** read the chip back and MD5 it against the target
   (`Get-FileHash -Algorithm MD5` on Windows; `md5sum` elsewhere). For a 64 KB chip, confirm
   **both 32 KB halves are identical**.
5. **Seat carefully** (check for bent pins), power on, and run `diconix_tiny_1band.prn`.

MD5 targets are in `MD5SUMS.txt` and [`10-legal.md`](10-legal.md).
