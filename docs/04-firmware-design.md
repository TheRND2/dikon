# 04 — M7 Firmware Design (how it works, and why)

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
Describes the shipping v5 design. Every "why" here was learned from a real bug — see
[the CHANGELOG](../CHANGELOG.md).*

M7 is a streaming PCL-raster interpreter that lives entirely in reclaimed ROM font space
(blob 0x2800–0x2F28) and drives the stock print engine. It never buffers a whole page — it
processes one 16-row band at a time into 8 KB of RAM. The pipeline:

```
ESC*  ─► M7STAR parser ─► DISPATCH ─► PROCESS_ROW ─► column buffers ─► EMIT ─► stock ring
 (dispatch hook)          (b/r/…)     (decode+bit)   COLSA/COLSB      (walk-back)  ↕ THR/DTHR throttle
```

## 1. Dispatch hook

The stock ESC dispatch table (0x196A) entry for `ESC*` is overwritten to jump to **M7STAR
(0x2800)**. `ESC&` and `ESC(` are pointed at **SWALLOW** (they are free/ignored on the plain
150 — harmless to consume). All other ESC handlers stay stock, so the printer's native text
path is untouched. This is 6 patched bytes in the dispatch table; the rest of M7 is the blob.

## 2. M7STAR — the PCL parameterized-sequence parser

After `ESC*` the group char **CLS** is read, then a parameter loop handles the PCL grammar
`ESC * <group> <sign?><digits><param-char> …`:

- **16-bit parameters (NPAR16).** Digits accumulate `NPAR16 = NPAR16×10 + digit` in a 16-bit
  register pair (DSLL-based ×10). *Why 16-bit:* an 8-bit accumulator wraps above 255; a
  1552-byte row (`*b1552W`) wrapped to garbage, under-consumed, and leaked raw raster into
  the text path — the bug that wedged v3d/v3e. Rows up to 65535 declared bytes now consume exactly.
- **Sign handling.** Leading `+`/`-` consumed, magnitude kept, sign discarded (PCL relative
  moves like `*p+30X` are ignored, but their bytes must not leak).
- **lowercase-continue / uppercase-final.** A **lowercase** param char (0x60–0x7A) dispatches
  that parameter and **loops for the next parameter of the same sequence** (NPAR16 reset to 0);
  an **uppercase/final** char (0x40–0x5E) dispatches and ends the sequence. *Why:* this is how
  `*b2m300W` works — `m` continues, `W` finalizes.
- **8-parameter cap (PARCNT).** At most 8 parameters per sequence; budget exhausted → RET.
  Bounds a malformed stream.
- **Group whitelist + leak-proof consume.** CLS in 0x60–0x7A runs the full parameter loop
  with **no-op dispatch for unknown groups**; a final `W`/`V` on an unknown group
  **consume-and-discards exactly NPAR16 bytes** (count-based, so an embedded 0x1B can't
  resync). CLS outside 0x60–0x7A RETs immediately (garbage rejection). *Why:* Gutenprint emits
  `*o2Q`, `*o5D`, `*g14W`, `*v6W` for models a user might pick; before this, `o`/`g`/`v` fell
  through and `2Q5D` printed as stray glyphs (the real "4 garbage chars per page" bug).
- **mode 0/2 decode; unknown-mode discard.** `(b,M)` stores NPAR16≤3 to MODEV; PROCESS_ROW
  only decodes **modes 0 (raw) and 2 (PCL TIFF/packbits)**. Any other mode (1, 3-delta, or
  dirty RAM) is **consumed count-based and printed blank**. *Why:* NokoPrint's DJ500 driver
  emits `*b3M` delta rows; decoding those as mode-2 RLE sprayed garbage. Blank-not-garbage,
  never a wedge; a later `*b2M` section recovers.
- **ESC-resync.** A raw `0x1B` where a digit/param char was expected → read the command char →
  `JMP 0x195D` (the stock dispatcher's guarded entry). The parser resyncs at the next valid
  ESC instead of eating it and leaking the tail as text.

## 3. PROCESS_ROW → column buffers (the interleave)

Each decoded source raster row is written into **column buffers** COLSA (0xC300) and COLSB
(0xC780), 1152 columns each:

- **PBIT** ORs input dots into output columns: **G=2** input dots per output column (the fixed
  300 dpi → carriage mapping). Columns beyond OUTW=1152 are discarded (the CBPLIM value
  compare — an earlier version compared against the *address* of the limit, not its value, and
  overran into the ring; fixed in v3e).
- **even/odd interleave (ROWK / SUB / TBIT).** A band is **16 output rows** built as **two
  interleaved 8-nozzle passes**: even rows (0,2,…,14) go to COLSA, odd rows (1,3,…,15) to
  COLSB, selected by ROWK parity; SUB counts **2 input rows per output row** (aspect 1:1).
  *Why interleave:* the 12-nozzle head prints 8 usable rows per pass at 96 dpi; weaving an
  even pass and an odd pass one 1/192" step apart doubles it to **true 192 dpi vertical** —
  the original endgame, done on-chip instead of on a PC.

## 4. EMIT — walk-back prepend into the stock ring

When a band completes (32 input rows), EMIT hands it to the **stock** print engine by
**prepending a stock ESC/P command stream into the input ring, walking the read pointer
backwards** so the stock parser reads M7's own bytes as if the host had sent them:

```
[ 6×(ESC L n1 n2 + column data) ]  CR  ESC J 2   ← pass A (even rows)
[ 6×(ESC L n1 n2 + column data) ]  CR  ESC J 22  ← pass B (odd rows), 1/192" offset
```

- **Why walk-back into the ring** (rather than call ESC L directly): the stock ESC L / ESC J /
  CR handlers are deeply interwoven with the print engine and its park/resume state; re-driving
  them *through their own front door* (the ring + dispatcher) reuses the entire proven engine
  with zero new engine code. EMIT runs **interrupts-off (DI)** during the walk so the producer
  can't fill the ring underneath it; the THR throttle holds the host BUSY meanwhile.
- **Why the exact walk-back count matters.** The walk must land the last written byte exactly
  on the original RP. Full-width v4 walks back **2360 = 236×10** bytes (v3b's rounded-up
  2368 re-fed 8 stale bytes every band → desync). v4b/v5 make it **variable** (see below).
- **Why NO leading CR.** v3d prepended a leading CR to force column-0 anchoring; on hardware
  that CR hit the stock CR handler (0x1B48→0x1B55) which checks *motion-in-flight before*
  buffer-empty, queued a pending print on an empty buffer, and made the *next* ESC L abort
  after its header — leaking 224 raster bytes into the text path → wedge. v3f removed the CR;
  every pass already ends with CR, so the anchor was redundant. (This bug was invisible to the
  stubbed simulator and only surfaced once the engine was un-stubbed — see doc 06/10.)

### Variable trimmed EMIT (v4b/v5) — head-travel optimization
Before walking back, **SCANPASS** finds the last inked column group per pass (LG); **PASSBYTES**
computes the exact byte count; EMIT walks back and writes **only** up to the last inked group.
A fully blank pass emits **no ESC L at all** — just `CR + ESC J` (8 bytes for a blank band).
*Why:* v4a always swept the full carriage even across blank margins; trimming cut emitted bytes
41–78% (the word doc halved). CR + ESC J 2 / 22 are **always** emitted, so vertical cadence and
total paper feed per band are byte-identical to the untrimmed version — only wasted head travel
is removed.

## 5. End-of-job flush (`*rB`) and blank-line advance (`*b#Y`)

- **Flush on `ESC*rB`.** EMIT fires only on a full 32-input-row band; a job whose row count
  isn't a multiple of 32 would strand the remainder. `ESC*rB` (end raster — present at the end
  of every DeskJet-500 driver job) now calls EMIT + CLEARCOLS on any partial band, then zeroes
  ROWK/SUB. If the job ended exactly on a band boundary it stays a no-op (no blank band).
  *Why:* without it, `rnd2labs.prn` (1263 rows = 39×32 + 15) lost its last 15 rows.
- **`ESC*b#Y` blank lines.** A final `Y` advances the vertical position NPAR16 times through
  the same band cadence (blank columns → the 8-byte quiet feed). *Why:* Gutenprint sends a
  297-line top margin and 131-line trailing gap as `*b#Y`; no-op'ing them collapsed the whole
  layout upward. Consumes no stream bytes, so it can't wedge.

## 6. The occupancy throttle (recap)

Every enqueue/dequeue passes through THR/DTHR (doc 03), which trip the stock `VV:C8` full-flag
at THRESH so the stock 0x1817 ACK routine holds the host BUSY. This is what keeps ring
occupancy below the EMIT walk-back cap at all times. It is the load-bearing safety invariant:
`occupancy_at_EMIT + walk-back ≤ 2816`, verified in every simulation run.
