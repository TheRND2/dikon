# 08 — Portability (150 Plus / 180si / 300w)

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
Condensed from `PORTABILITY.md` (2026-08-17), a byte-level verification of every v5 patch-site
assertion against each target ROM. Analysis script: `outputs/m7v3c/portcheck.py`.*

## Verdict: nothing drops in; nothing is merely "shifted"

| Target | Dump | Verdict | One-line reason |
|---|---|---|---|
| **150 Plus** | `diconix-150-plus-take2-M27C512-DIP28.BIN` (64 K, mirrored 32 K; MD5 `ad429373…`) | **REBUILD-NEEDED** | Different code base. **0 of 14** patch-site signatures anywhere; ring relocated **and smaller than v5's max walk-back**; blob window is live code/data |
| 150 Plus | `diconix-150-plus-mbm27C512-DIP28.BIN` | N/A | All-zero dump (DEAD). Excluded |
| **180si** | `diconix-180si-rom.bin` (true 64 K; MD5 `dc06d942…`) | **REBUILD-NEEDED** | Different code base. 0 patch sites; **no** `$D3xx`/`$DE0D` ring literals at all; blob window occupied; CALT table 1/64 match |
| **300w** | `diconix300w-UPD27C512-DIP28.BIN` (true 64 K; MD5 `57e88896…`) | **REBUILD-NEEDED** (out of scope) | Different board (RAM base 0x8100), Epson/IBM dual personality, ring ~0xDAA0. Not a 150-family target |

Every whole-image search for v5's stock-byte signatures came back **NOWHERE** (only 2–4-byte
idiom coincidences). The 150 Plus and 180si are separate builds of a **later firmware
generation** — only 2 of the 150's ESC handlers survive byte-exact into the Plus; the
Plus/180si share the 180si-generation dispatcher and command set. Sanity: all 14 sites verify
MATCH on the 150 stock image, so the checker is sound.

## Why nothing transfers — the three walls

1. **The ring moved and reshaped.** v5 hooks the 150's ring control block
   `0xD301…0xD30B` (WP=$D309, RP=$D30B, ring 0xD30D–0xDE0C = 2816 B).
   - *150 Plus:* equivalent cluster at `0xD5F7…0xD60A` — different addresses, **7 slots not 6**,
     ring ~0xD60C–0xDE0D ≈ **2049 B**. v5's EMIT walk-back max is **2360 B > 2049** — the
     full-band emit **cannot fit the Plus's ring at all**, and the occupancy invariant
     (`400 + 2360 ≤ 2760`) is **unsatisfiable**. That is a design change, not a relocation.
   - *180si:* cluster at `0xD66C…D679`; **no `$DE0D` literal** — even the ring end moved. Trace from scratch.
   - *300w:* cluster at `0xDAA0…DACD`; different RAM map entirely (SP=0x8100, MM=0x00).
2. **The dispatcher and free hook slots differ.** The 150 has a flat table (entry
   `0x1928 + 2×char`, ignore 0x1A1E) and `& ' ( )` are free. The **Plus makes `& ' ( )` live
   commands** (`'`=fine feed, `(`/`)`=density modes) via a hybrid dispatcher — v5's SWALLOW
   hooks on `&`/`(` would destroy real functionality. Free-on-all-models slots: `+ . 8 9 ; V X [ ]`.
   The 300w has **two** dispatchers (Epson + IBM personalities).
3. **The CALT table and verified-free RAM differ.** M7 depends on `getbyte = CALT` through the
   stock vector table (0/64 to 1/64 match on the targets), the `VV:A6.80` engine-idle flag,
   `VV:C8` host-ACK flag, resync entry 0x195D, and verified-free RAM 0xC269–0xCBFF — **none of
   which hold on any target** (the Plus's VV-page usage already extends past 0xC1D6, RAM never
   audited). And the Plus has **no ≥512 B dead-code ROM window** to host the blob (the 150's
   0x2800–0x2FFF window was *proven unreferenced*, not merely empty); the 180si does have 4.6 KB
   of genuine `0xFF` filler at 0xB8E7/0xF4E5.

## What a port actually requires

The **algorithmic core ports fine** — M7STAR / DISPATCH / DISCARD / PROCESS_ROW / SCANPASS /
PASSBYTES / EMIT are assembled from `build_m7v5.py` with symbolic labels, so retargeting is a
constants/entry-point job, not a rewrite. Per target you must re-derive: (1) the ring WP/RP and
true size; (2) **resize the EMIT** if the ring is smaller than the walk-back (the one genuine
design change — Plus); (3) the dispatcher hook slot (avoid live commands; prefer `+`); (4) a
≥2.4 KB free RAM window for column buffers; (5) a ≥2.5 KB dead-code ROM window for the blob
(or grow to true 64 K on a 27C512 with A15 driven = board change); (6) the engine-idle and
host-ACK flag equivalents; (7) re-verify no ROM checksum on the boot path.

- **150 Plus** — moderate effort, hardware-plausible, but needs the EMIT resize (ring too small).
- **180si** — same seven steps against a bigger unknown, minus the space problem (has FF filler);
  also dual-personality (Epson + IBM) — hook the selected personality, ideally both.
- **300w** — **do not port.** Different board, RAM map, dual dispatchers, wide-carriage mechanics
  (v5's OUTW=1152 and band cadence are 150-head-specific). Separate project.

**Practical note:** the Plus/180si already implement most of what M7 adds (6 density modes,
`ESC'` fine feed, 8 `ESC*` modes, 3 quality levels). Before investing in a port, capture what
their native `ESC*` raster path accepts — the Gutenprint/PCL gap that motivated v5 may be
smaller or different there. The port-worthy pieces are v5's **safety semantics** (leak-free
unknown-group/binary-payload discard, unsupported-mode blank-not-garbage) and the **occupancy
throttle**, re-implemented against the target's own ring.
