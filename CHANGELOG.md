# Changelog

All notable changes to **DiKon** — the RND2 Labs PCL3 raster firmware for the Kodak
Diconix 150, formerly the "Diconix 150 M7" project — newest first. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/). This is the "why it was done this way" record:
each entry notes what changed and the bug that drove it. Narrative source: the dated project
notes and the RND2 Labs hub. Project: [thernd2.com/diconix](https://thernd2.com/diconix).

Firmware MD5s are in [`README.md`](README.md#md5-reference) and [`docs/10-legal.md`](docs/10-legal.md).

---

## [v5i] — DiKon — recommended burn — 2026-08-18
**Self-test row variety restored (v5h made five of six diagnostic rows identical).**

### Changed
- **FONT VARIETY replaces the v5h font-force.** v5h's 1-byte 0x0ACE force fixed the
  sacrificed-font corruption but rendered five of the six self-test diagnostic rows in
  the same class-1 font — metal-confirmed 2026-08-18 (clean page, no corruption, but
  "all identical blocks"). v5i reverts 0x0ACE to STOCK and instead rewrites the
  class→parameter-block pointer table at **0x0AFF** so every class 0-7 loads a block
  whose glyph base is one of the two intact fonts — the same safety guarantee,
  delivered one level down — while per-class METRICS differ: class 0 CONDENSED
  (60 units/char), 1 NORMAL (80), 2 ITALIC (stock 0x5AE8), 3 TIGHT (70), 4 EXPANDED
  (100), 6 WIDE (120), 5/7 NORMAL. Four new 7-byte parameter blocks live at
  **0x0820-0x083B**, inside the old self-test text block (dead since v5t relocated the
  text to 0x2F29) — verified in the rig: 0 reads, 0 executions across the full
  self-test; the dasm "CALF $0860/$087B" hits are font data misdisassembled as code.
- Banner version string `M7V5i`; everything else identical to v5h (1986 date,
  0x2FF4 ceiling, v5u code).

### Validation (2026-08-18, emulator)
- clstest: six modes load {3C8E/60, 3C8E/80, 5AE8 italic, 3C8E/70, 3C8E/100,
  3C8E/120} — all intact bases, distinct metrics; asserted in the build (every
  table entry must resolve to base 0x3C8E s21 or 0x5AE8 s24).
- Full self-test STRICT PASS (TRMAX 0xCBA7, 0 violations); full-run pitch histogram:
  440 glyphs each at 60/70/100/120 units + 1129 at 80 — five row sizes provably
  rendered. Banner decodes (`DiKon M7V5i`, `1986`).
- Probe disp=1152 clamp-neutral: v5t control FAIL (160 viol) / v5i PASS.
- Print path: emit streams byte-identical to v5u on gp_dj500 + tiny 1/3-band.
- Diff vs v5u = 184 bytes = blocks (0x0820-0x083B) + table (0x0AFF-0x0B0E) + banner.
- 64K halves identical. Sim-validated; metal confirmation pending (v5h's font-force
  is metal-proven; v5i's table mechanism is the same loader one level down).

### Known cosmetic limit
The original four TYPEFACES cannot return — two of them are stored where the M7
blob lives. Variety is by metrics + italic. Full multi-typeface self-test returns
with the clean-room ROM (DiKon CR), which owns all font slots.

—-

## [v5h] — DiKon — superseded by v5i (safe; five diag rows identical) — 2026-08-18
**v5g WITHDRAWN — two metal regressions root-caused + release year corrected to 1986.**

### Fixed
- **v5g overran the metal-proven text ceiling by 6 bytes.** v5g's ">=0x2FFF is safe"
  ceiling came from a mis-recorded v5u extent: v5u (the burn that printed) actually ends
  at **0x2FF4**, and **0x2FF5-0x3000 is glyph cell 240 of the stride-12 font at 0x24B5 —
  virgin stock in every firmware that ever worked on metal**. v5g wrote 0x2FF5-0x2FFA.
  v5h clips the banner to **0x2F29-0x2FF4** (204 B, body indents 2→1), asserted in the
  build (len<=204, end<=0x2FF4, `[0x2FF5:]` virgin stock).
- **Self-test diagnostic-row corruption root-caused and fixed (the FONT-FORCE).** The M7
  blob + banner occupy glyph cells of two of the four resident fonts (0x2D61 s21: cells
  `!`-`@`; 0x24B5 s12: cells `g`+). The self-test's six sliding-ASCII rows render classes
  {0,1,2,3,4,6} (VV:77 modes 00/01/02/20/80/A0 → 0x0AE4), so four rows walk the
  sacrificed cells on metal — exactly the corruption in the 2026-08-18 v5g self-test
  photo (`!`-`@` garbage / `A`+ clean in two rows; `a`-`f` clean / `g`+ garbage in two).
  Stock already ships a quality lock: with VV:DF bit7 (DIP) set, 0x0ACB-0x0AD2 forces
  every class to 1 — or 2 for italic — and both of those fonts (0x3C8E / 0x5AE8) are
  fully intact. **v5h makes the force unconditional: one byte, `0x0ACE: JR → NOP`.**
  This also closes the v5f/v5g crash class for good: stray host text (e.g. Windows PJL
  probes printed as text) can no longer walk dead glyph cells and derail the renderer.
- **Release year corrected: the Kodak Diconix 150 was released in 1986** (not 1988).
  Banner line is now `KODAK DICONIX 150 1986`; all docs updated.

### Validation (2026-08-18, emulator — awaiting metal confirmation)
- Class-loader unit test (`clstest` mode of the strict rig): stock with DIP quality-lock
  off loads font bases {2D61,3C8E,5AE8,24B5,2D61,24B5} for the six diagnostic modes; v5h
  loads {3C8E x5, 5AE8} in **both** DIP states == byte-identical block loads to Kodak's
  own quality-lock mode.
- Full self-test: STRICT PASS (TRMAX 0xCBA7, 0 violations, headroom 344 B); page decodes
  to the exact v5h banner (`DiKon M7V5h`, `1986`). Banner-line probe disp=1152
  clamp-neutral: v5t positive control FAIL (160 violations) / v5u PASS / v5h PASS.
- Print path: whole-ROM diff vs v5u = **148 bytes = 0x0ACE + banner text only**; audit-rig
  emit streams **byte-identical to v5u** on gp_dj500.prn and the tiny 1/3-band bench jobs;
  full audit traces line-identical (0 bad-ACKs, 0 walk-back/size/first-byte violations).
- 64K image: both 32K halves identical.

### Rules (supersede v5g's)
- **The self-test text stream must end at or below 0x2FF4** (the metal-proven v5u
  extent). 0x2FF5+ stays virgin stock. The earlier "0x2FFF ceiling" is WRONG.
- All text (self-test and host) renders via the intact 0x3C8E/0x5AE8 fonts only.

—-

## [v5g] — DiKon — WITHDRAWN 2026-08-18 (overran the metal ceiling by 6 bytes; use v5h) — 2026-08-18
**v5f WITHDRAWN — 0x3000 overwrite bricked metal; v5g = clipped banner.**

### Fixed
- **v5f bricked real hardware**: constant BUSY on every interface, crash/reset loop every
  few seconds, garbage when briefly stable. Root cause: the v5f banner extended to
  **0x3000–0x3018**, which is **live resident-font glyph storage** — cells for `@`, `A`
  (whole cell 0x3001–0x3015) and `B` of the stride-21 font at base **0x2D61**, plus cells
  240–242 of the stride-12 font at base **0x24B5**. The bases live as *data* in the font
  parameter blocks at 0x0B0F/0x0B24 (pointer table 0x0AFF, `LDEAX (HL+A)` @0x0ADA, block
  copied to 0xC194, glyph ptr = base + stride×index @0x0BB9–0x0BC7) — invisible to an
  instruction-operand scan, and never exercised by the emulator rig, whose init/jobs only
  selected the 0x3C8E/0x5AE8 quality classes. The `LXI DE,$3000` @0x046E is genuinely a
  numeric sensor-calibration bound (not a pointer) — that part of the v5f scan was right.
- **v5g**: same seven banner lines, same DW/bold title structure (DW `DiKon`, bold
  `DiKon M7V5g`), stream clipped 240 → 210 B (indents 4→2, commas dropped,
  `WAS: Epson 96dpi`, `300dpi -> 192x1152`, `Driver: HP DJ500`) so it fits
  **0x2F29–0x2FFA** with 5 B spare and **ZERO bytes at or above 0x3000** — asserted three
  ways in the build (stream ≤215 B, end ≤0x2FFE, `[0x3000:0x8000]` virgin stock).

### Validation
- Code byte-identical to v5u (blob + hooks asserted); diff vs v5u = 170 bytes, all inside
  0x2F44–0x2FFA. word.prn regression emit **byte-identical to v5u**
  (`5cf055414c3eb6c7b4a94d6d325ff00d`). Strict dot-cell rig: v5t positive control fires
  (160 violations), v5g STRICT PASS (probe + full page, 0 violations, read-watch
  0x3000–0x30FF = 0). Port-diff: free-run log byte-identical to stock; one-byte-strobe log
  byte-identical to v5u (only the documented 11-step THR /ACK delay vs stock).
- **Permanent rule: 0x2F29–0x2FFF is the text ceiling — never place data at ≥0x3000.**

---

## [v5f] — DiKon — WITHDRAWN 2026-08-18 (bricked hardware; use v5g) — 2026-08-17
The project's rename to **DiKon**, and the new self-test banner, safely.

### Changed
- **Rebrand: the project is now DiKon** (RND2 Labs / TheRND2, thernd2.com/diconix); the repo
  is `dikon-firmware`. The printer remains the Kodak Diconix 150; "M7" survives as the
  firmware lineage name.
- **New DiKon self-test banner** — data-only on top of v5u (205 bytes, all inside the text
  region 0x2F29–0x3018; print path **byte-identical**, regression emit MD5
  `5cf055414c3eb6c7b4a94d6d325ff00d`): `RND2 LABS` + **DiKon** (bold + double-wide) +
  **M7V5f** (bold), `KODAK DICONIX 150, 1988`, the WAS/NOW lines, the driver line, and
  `thernd2.com/diconix`, over the stock star rows and head diagnostics.
- **Self-test text window extended to 0x2F29–0x3018.** 0x3000–0x30FF verified free with the
  same method as the original window: dasm scan (0 stock operand refs into 0x3000–0x30FF) +
  runtime read-watch (0 reads across full print jobs and self-tests).

### Added
- **Safe double-wide budget, derived and asserted in the build.** The glyph-advance doubling
  (0x0C48 / 0x0C2C / 0x0DDA / 0x2019) tests **bit1 (double-wide) only** — bold (bit0) is
  advance- and extent-neutral, so bold is safe on the whole title. The DW run is capped at
  **≤ 7 glyphs** (the strongest hardware-proven bound: the stock page's 7-glyph `DICONIX`);
  `DiKon` (5 glyphs) renders DW, ` M7V5f` bold-only. DW-run length, attribute balance
  (E<W1<W0<F<CR) and title extent (+31 ≤ 0xCCFF) are build assertions.
- **Strict dot-cell validator** (`main_dikon_selftest.cpp`, the unstubbed rig + a strict RAM
  model of the dot-cell buffer **0xC260–0xCCFF**): any render-path write into 0xCD00–0xD2FF
  fails the run. v5t reproduces as the positive control (fails at stale-line displacement
  1152 — 160 writes at 0xCD00–0xCDE7, straight over 0xCD18/0xCD7C); v5u and v5f pass; the
  v5f full self-test page is a **STRICT PASS** with 0 violations.

## [v5u] — 2026-08-17
### Fixed
- **v5t self-test glyph corruption.** The v5t banner's **14-position double-wide run** could
  overrun the dot-cell buffer past 0xCD00 in the engine-overlap regime (banner streaming in
  against a stale line while the star row still prints), corrupting live variables (0xCD18,
  per-char queue 0xCD7C+). v5u restores a safe self-test text stream; **every v5 print-path
  byte is identical** (32K MD5 `f0f447ba9cd91fa16c8a6dddbfd7ce1b`).

## [v5t] — superseded by v5f — 2026-08-17
The first RND2 Labs custom self-test page. **Superseded:** its 14-position double-wide run
can corrupt the self-test in the engine-overlap regime (see v5u/v5f). Prebuilt v5t images
were dropped from `firmware/`; the `.ips` remains in `patch/` for reproducibility.

### Changed
- **Data-only patch on top of v5.** Relocates the stock self-test TEXT stream into the free
  ROM window after the blob (0x2F29–0x2FFE) and repoints one operand (0x075F–0x0760:
  `20 08` → `29 2F`). **Every v5 code byte is byte-identical; the blob is identical** — only
  the printed self-test page changes to: RND2 Labs / M7 FIRMWARE v5 / thernd2.com/diconix /
  "PCL raster 300dpi 1152 dots" / "MOD BY TheRND2 / RND2 Labs 2026". The star rows and
  sliding-ASCII head diagnostics are the unchanged stock script.
- Burn image: `d150_m7v5t_W27C512.bin`.

## [v5] — shipping firmware — 2026-08-17
Gutenprint `pcl-500` compatibility (the engine NokoPrint runs on Android).

### Fixed
- **`*o2Q` / `*o5D` glyph leak** ("4 garbage chars per page" at ≥300 dpi): any lowercase
  group (`o`, `g`, `v`…) now runs the full parameter loop with no-op dispatch instead of
  falling through and printing `2Q5D` as stray glyphs.
- **Unknown-group binary payload leak:** a final `W`/`V` on a non-`r`/`b` group now
  consume-discards exactly NPAR16 bytes (count-based, so an embedded `0x1B` can't resync).
- **Collapsed layout:** `ESC*b#Y` now performs a **blank-line vertical advance** (fixes the
  no-op'd 297-line top margin and 131-line trailing gap Gutenprint emits).

### Notes
- Mode 3 (delta row) deliberately **not** implemented — Gutenprint cannot emit it, and a
  seedless decode over OR-accumulating buffers would be wrong.

## [v4b] — 2026-08-17
### Added
- **Variable-length trimmed EMIT.** SCANPASS finds the last inked column group; PASSBYTES
  computes the exact byte count; EMIT walks back and writes only that. A blank pass emits no
  `ESC L` at all (a blank band = 8 bytes). Cut emitted bytes 41–78% with **pixel-identical**
  output — `CR` + `ESC J` are always emitted so vertical cadence and paper feed are unchanged.
### Fixed
- **Unknown-mode safety.** PROCESS_ROW gates at entry to MODEV ∈ {0,2}; any other mode
  (notably NokoPrint's `*b3M` delta) is consume-and-discarded **blank, never garbage**.
  *Drove it:* v4a accepted mode 3 and misparsed the delta stream as mode-2 RLE → garbage.

## [v4a] — 2026-08-16
### Fixed
- **End-of-job flush on `ESC*rB`.** EMIT only fires on a full 32-input-row band, so a job
  whose row count isn't a multiple of 32 stranded the remainder (`rnd2labs.prn`: 1263 =
  39×32 + **15 lost**). `ESC*rB` now flushes the partial band (and stays a no-op if the job
  ended exactly on a band boundary — no blank band).

## [v4] — 2026-08-16
### Changed
- **Full carriage width: 768 → 1152 columns** (scale both axes 3→2; PBIT G=2, SUB=2, aspect
  preserved). Column buffers relocated to the verified-free window **0xC300–0xCBFF** (avoids
  the 0xCD08 stock vars that crashed v3b). Walk-back **2360 = 236×10 exact** (v3b's rounded
  148×16 = 2368 re-fed 8 stale bytes/band). THRESH dropped to **400** (ring 2816 − 2360 = 456
  cap). Hardware-proven.

## [v3f] — first fully clean burn (768 wide) — 2026-08-16
### Fixed
- **Removed the leading CR** from EMIT (walk-back back to 1576 = 197×8) — the anchor was
  redundant once the leak-proof parser removed the only thing that ever moved the column
  origin. **This was the v3d/v3e killer** (see below).
### Added
- EMIT **engine-idle guard**: spin on `VV:A6.80` until motion clears before the interrupts-off
  walk-back. First ROM fully clean in the unstubbed rig at every regime; RAM-pattern immune.

## [v3e] — DO NOT BURN — 2026-08-16
Shares v3d's leading-CR wedge. Chip image `fbec47eb…`.
### Added
- **16-bit parser (NPAR16 / NREM16).** An 8-bit accumulator wrapped on rows >255 B,
  under-consumed, and leaked raw raster; rows up to 65535 declared bytes now consume exactly.
- **PBIT limit fix** — it had compared CBP against the *address* of the limit, not its
  *value*, so wide RLE rows overran into the ring.
- RLE clamp to NREM16; re-entry hardening; ESC-resync.

## [v3d] — DO NOT BURN — introduced the killer regression — 2026-08-15
### Added
- Leak-proof M7STAR parser (fixes v3c's leaked `+61Y` margin digits printing as text).
### Broken
- **Prepended a leading CR to EMIT** to force column-0 anchoring. On hardware that CR hit the
  stock CR handler (0x1B48→0x1B55), which checks motion-in-flight *before* buffer-empty,
  queued a pending print on an empty buffer, and made the next `ESC L` abort after its header
  → **224 raster bytes leaked into the text path → hard wedge**. The stubbed simulator hid it;
  the unstubbed `dico_audit2` rig reproduced it instruction-for-instruction.

## [v3c] — the occupancy throttle (the RIGHT model) — 2026-08-15
### Fixed
- **Throttle by riding the stock full-flag `VV:C8`**, not by an invented BUSY path. THR
  (enqueue, @0x0609) trips C8 at THRESH=1200; the mandatory dequeue-side twin **DTHR**
  (@0x0644) clears it — the stock C8-clear only runs when WP==RP, so a threshold-tripped C8
  would never clear on its own. First graphic on hardware via this model.
- Also fixed v3a's inverted SWALLOW `GTI` branches and moved the `ESC(` hook to its correct
  table slot (0x1978).

## [v3a / v3b] — the read-gate throttle (WRONG model) — 2026-08-14
### Broken
- **Read-gate throttle** assumed "an un-read 0x8000 data latch holds BUSY." Disassembly proved
  BUSY is asserted by the **stock full-logic** (`VV:C8` @0x0610 + a Port C line @0x0272), so
  the read-gate never asserted BUSY and **v3b did not throttle on hardware**. A separate v3b
  full-width attempt also crashed from a **RAM collision** (column buffers at 0xC700–0xD000
  spanned stock vars 0xCD08/0xCD18/0xCD7C). *Lesson: don't invent a BUSY path; ride the stock one.*

## [v2b / v2c] — the interrupt-during-EMIT smear — 2026-08-14
### Broken
- Byte-perfect in the emulator but **smeared black on hardware**: the `ESC L` fire path runs
  with interrupts ON, so the Centronics STROBE producer kept filling the ring during EMIT and
  the prepend clobbered unread rows. First appearance of the core tension — EMIT writes into
  the same ring the host is filling.

---

## The M-series (proving the platform on metal)

| Milestone | Date | What / why |
|---|---|---|
| **M7** | 2026-08 | The endgame: move the *entire* PCL front-end on-chip so no PC sits in the loop — phone-direct printing. Everything above is the M7 hardening arc. |
| **M6** | HW 2026-08-13 | J2/J22 interleave → **true 192 dpi vertical**. M6i printed a real Windows DeskJet-500 PCL3 test page at on-chip interleave. |
| **M5** | 2026-08 | M5a: wide rows via chunked `ESC L` segments. M5b: DeskJet 500 PCL3 front-end (one grammar for phone + Windows). |
| **M4** | HW | First **streaming** multi-band PCL raster from any host with zero driver support. Main loop + stock `ESC L` from the ring = the production print path. |
| **M2 / M3** | 2026-08-10 | Instructive failures (PCL echoed as text; early eject). Root causes fixed structurally in M4. |
| **M1d** | HW 2026-07-27 | `ESC*r1A / ESC*b12W… / ESC*rC` → 12 correctly-oriented arrows. Genuine PCL parsing on metal. |
| **M1a–M1c** | HW 2026-07-15/25 | Dispatch hook prints a bar; host bytes reach the head; 8-row transpose. |
| **M0** | HW 2026-07-15 | Boot/burn pipeline: wrap head-load + feed as callable subs, no behavior change. Proves the toolchain. |

## Chip lineage / burn advice
- **APPLY:** `patch/d150_dikon_v5i.ips` (**DiKon v5i — recommended**) to a stock dump you read
  off your own printer. `apply_patch.py --target dikon` defaults to it, verifies the stock MD5
  going in and both output MD5s coming out, and refuses to write on any mismatch.
  **No prebuilt ROM images ship in this repo** — see [`docs/10-legal.md`](docs/10-legal.md).
- **Expected results:** stock in `a258fa60ac1611b885fd32aad2dd2b58` → 32 KB
  `03a386608973e1c686d49d1ef0439410` → 64 KB doubled `2d0d67cc221731332a82db06d4a3da2d`.
- **NEVER burn: v5f** — it bricked real hardware (banner written into live glyph storage at
  0x3000; see the v5g entry above). **NEVER burn v5g** — withdrawn, overran the metal-proven
  0x2FF4 text ceiling by six bytes. Also never burn v3e `fbec47eb…` or v3d `f63777a9…`
  (leading-CR wedge); v3a/v3b (read-gate) retired.
- **Superseded but safe:** v5h (clean page, but five of six diagnostic rows render in one
  font) · v5u · v5 · v4b · v4a · v3f (proven, 768-wide).
- On a 64 KB chip, always verify **both 32 KB halves are identical** — a half-select fault runs
  stock-looking code with mod vectors = the "eats the job silently" phantom.
