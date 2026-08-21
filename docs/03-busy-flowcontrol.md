# 03 — Centronics BUSY/ACK & Flow Control (the key RE discovery)

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
This mechanism took two failed hardware burns to understand correctly. It is the crux of
why M7 works. Cross-checked against the authoritative hub notes
(`DICONIX_M7v3b_HW_RESULT`, `DICONIX_M7v3_PLAN`, `diconix-m7v3c-firmware`) — consistent.*

## The stock hardware handshake

The Diconix 150 uses a standard Centronics handshake, and it is **hardware-driven by the
data latch plus the stock full-logic** — not by a software strobe near the read:

1. The host places a byte on the parallel data lines and pulses **/STROBE** (INTF1).
2. Hardware **latches the byte at 0x8000 and asserts BUSY** to the host.
3. The firmware's receive path (producer `0x05E9`, `SKIT F1`) reads the data latch
   (`CALT $009A` → 0x1A29), enqueues the byte into the ring (0xD30D–0xDE0C), and
4. **releases the host by pulsing /ACK on PC0** via the ACK routine at **0x1817**
   (`CALT $0080`). The receive path also drives Port C (`ORI PC,$04` @0x0272).
5. When the ring is genuinely full (WP==RP after a store), the stock code sets the
   **buffer-full flag `VV:C8` (0xC1C8) at 0x0610** (the "ring collision" store
   `MVIW VV:C8,$01`), and clears it at **0x065A–0x0661** once a byte is consumed and the
   ring is no longer full. While C8 is set, the ACK routine at 0x1817 **withholds the PC0
   pulse**, so the host stays BUSY-blocked.

So the true BUSY assertion is driven by the **stock full-logic (VV:C8 + a Port C line)**,
and the release is the **PC0 /ACK pulse in 0x1817, gated by VV:C8**.

## The read-gate theory — and why it was WRONG

M7 v3a/v3b throttled with a **read-gate**: at the two `SKIT F1` producer sites (0x05E9 and
0x222E), *before* reading 0x8000, compute ring occupancy `(WP − RP) mod 2816`; if it exceeded
~1240, **skip the read this pass**, on the assumption that *"an un-read data latch keeps BUSY
asserted in hardware."*

That assumption is **false**, and it cost a hardware burn to learn:

> The read-gate throttle assumed "not reading $8000 holds BUSY (hardware latch)." Disasm shows
> the receive path ALSO drives PORT C (`ORI PC,$04` @0x0272) and the stock full path sets C8
> (`MVIW VV:C8,1` @0x0610). ⇒ BUSY is asserted by the STOCK full-logic (C8 + a port line),
> NOT purely by the un-read data latch. If so, the read-gate throttle NEVER asserts BUSY →
> no throttling.  — *DICONIX_M7v3b_HW_RESULT_2026-08-14*

v3b printed the converter path flawlessly (it rode the proven stock BUSY path) but the
read-gate front-end never actually stalled the host — occupancy blew past the walk-back cap
and the EMIT prepend clobbered unread rows → garbage. **The un-read latch does not hold BUSY;
only the stock full-logic does.**

## The correct model — occupancy throttle riding VV:C8 (v3c onward)

The fix: don't invent a new BUSY path — **ride the proven stock one.** Trip the stock full-flag
`VV:C8` early, at a chosen occupancy threshold, so the stock ACK routine 0x1817 withholds the
PC0 pulse exactly as it does when the ring is really full. Two hooks, one on each side:

- **THR** (enqueue side, entered by `JMP` from the patched **0x0609**): after each store,
  compute `occ = (WP − RP) mod 2816`; if `occ ≥ THRESH`, `MVIW VV:C8,$01` → host BUSY-waits.
- **DTHR** (dequeue side, entered by `JMP` from the patched **0x0644**): after committing the
  new RP, if C8 is set and occupancy has dropped back below THRESH, `MVIW VV:C8,$00` and pulse
  `CALT $0080` (the 0x1817 ACK) — same order as the stock clear at 0x065E/0x0661.

Why the dequeue-side twin is mandatory (a spec correction found against the real code):

> The stock C8-clear at 0x065A–0x0661 is only reached when **WP==RP** (stock C8 ⇔ ring
> genuinely FULL). With C8 tripped at occ=THRESH (WP≠RP) the stock consume path never clears
> C8: the ring would drain to empty, then 0x065A would misread empty-as-full and consume a
> stale byte. So the throttle has a dequeue-side twin (DTHR).

### The DTHR clear, verbatim from the disassembly (v3c)

```
dthr_clr:
2C4B: A2            POP  DE
2C4C: 71 C8 00      MVIW VV:C8,00   ; resume
2C4F: 80            CALT $0080      ; $1817 ACK pulse (same order as stock 0x065E/0x0661)
dthr_out:
2C50: 54 48 06      JMP  0x0648     ; stock consume tail (CALL 067F / MVI A,1 / ... / RET)
```

Net effect: **per-byte pacing pinned at the threshold; C8 is always clear again well before
the ring empties**, so the stock empty-as-full path can never trigger. Only the normal
enqueue/dequeue paths are patched; the lookahead paths (0x0617+/0x06CC, gated by VV:DF bit7 /
VV:2E) are stock and were confirmed never entered in simulation.

## The threshold, and why it changes with band width

The throttle keeps occupancy low enough that EMIT's ring **walk-back prepend** (doc 04) never
overruns unread host bytes. THRESH is derived from `ring(2816) − walk-back`:

| Firmware | Band width | Walk-back per band | THRESH (compare) | Cap = 2816 − walkback | Margin |
|---|---|---|---|---|---|
| v3c | 768 cols | 1576 B | 1200 (1199) | 1240 | ~40 |
| v3d/v3e/v3f | 768 cols | 1576/1577 B | 1152 (1151) | 1239 | 86 |
| v4 / v4a / v5 | **1152 cols** | up to **2360 B** | **400 (399)** | 456 | 56 |

Measured worst-case occupancy at any EMIT in the full-width builds: **≤ 391**, so
`391 + 2360 = 2751 ≤ 2816` — the invariant holds in every simulation run. Throughout, the
host is BUSY-throttled during EMIT's interrupt-off walk-back, so no byte is ever lost.
