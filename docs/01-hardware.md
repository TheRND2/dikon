# 01 — Diconix 150 Hardware

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
Sources: photo-verified hardware map (2026-07-26 board photos), bench continuity map, ROM disassembly.*

The board is silkscreened **UK-EP01B / -708V MAIN CONTROL PWB** (stamp B0256) — the plain
Diconix 150 board. (The 180si is the EP01A variant with an added D65006G121 gate array; the
plain 150 has **no gate array**.)

## CPU — NEC uPD78C10

| | |
|---|---|
| Part | **NEC D78C10G**, QFP-64 (IC4), date code 8604EK |
| Core | ROM-less uPD78C10, 8-bit, full **16-bit external bus** (AD0–7 multiplexed + AB8–15 on port F) |
| Clock | **11.0592 MHz** resonator (green "11059 NMN" module at silk "X") — a serial-friendly frequency |
| On-chip | 8-bit ADC AN0–7 (battery / sensor sensing), 2× timers, USART |
| Key pins | PF0/AB8=41 … PF5/AB13=46, PF6/AB14=47, PF7/AB15=48; ALE=40, /WR=39, /RD=38; PC7/CO1=18, PC6/CO0=17 |

The 78C10 boots from low memory (vector/dispatch table led by opcode `0xBA` at 0x0000);
the reset/interrupt vectors at top of memory are blank `0xFF`. The 150 and 180si share the
same boot signature (`BA 54 2C 00 …`) — same CPU family, 180si is a superset build.

## ROM — 32 KB, socketed

| | |
|---|---|
| Stock part | **Fujitsu MBM27C256-25** (IC7), 32 KB EPROM, socketed DIP-28 |
| Address window | **0x0000–0x7FFF only** (A15=0 selects ROM /CE) |
| Checksum | **None on the boot path** — verified; safe to reflash |
| Stock MD5 | `a258fa60ac1611b885fd32aad2dd2b58` |

**W27C512 drop-in (recommended for reflashing):** the socket is 27C256-wired (pin 1 = Vpp
strapped to +5 V, pin 27 = A14). A **W27C512** (64 KB, electrically erasable, cheap) works
as a **zero-mod drop-in** if you program the **same 32 KB image into both halves** — pin 1
(A15) sits on the old +5 V Vpp trace, so the chip permanently serves one half and either
half must read identically. `apply_patch.py` produces the doubled image for you.

### The 512K question (for the record)
Only 32 KB is ever *visible* — that is a **decode** limit, not a chip limit. The whole
address decoder is one 74HC10 (IC1) + one 74HC04 (IC2): ROM is selected only for A15=0; the
upper half of the 78C10's 64 KB space holds the head latch (0x8000) and SRAM (0xC000). A
512K chip can never appear as 64 KB of linear ROM here without a bank-switch bodge (lift ROM
pin 1, drive A15 from a spare CPU line). Not needed for M7 — the whole PCL front-end fits in
stock 32 KB by reclaiming the resident font bitmaps (see [`02-memory-map.md`](02-memory-map.md)).

## RAM — the only 8 KB

| | |
|---|---|
| Part | **Sony CXK5864M-15L** (IC9), 8K×8 CMOS SRAM (the ONLY RAM on the board) |
| Address window | **0xC000–0xDFFF** |
| Note | 0xE000–0xFFFF decodes to **nothing** — free real estate if a decode tweak were added |

RAM, not ROM, is the real constraint for adding features: 8 KB total, with the 2816-byte
Centronics input ring + stock variables already resident. Large raster page buffers are
impossible; M7 streams one band at a time.

## The 0x8000 memory-mapped head/data latch (the key I/O port)

A single memory-mapped address, **0x8000**, is a **dual latch** — write and read are two
different physical latches on the same address:

- **WRITE 0x8000 → head latch.** `MOV ($8000),A` at ROM **0x1A2E** clocks a nozzle-fire
  pattern into IC12 (74HC174 hex D-FF) → head drivers IC5/IC6 (TD62-series darlingtons)
  fire the 12 thermal nozzles from the +22 V head supply.
- **READ 0x8000 → Centronics data latch.** The parallel-port data byte the host strobed in
  is read back at ROM **0x1A29** (reached via `CALT $009A`). Reading it is part of the
  hardware Centronics handshake (see [`03-busy-flowcontrol.md`](03-busy-flowcontrol.md)).

Address decode (74HC10 + 74HC04): A15=0 → ROM /CE · 0x8000 → head/data latch · 0xC000 → SRAM /CS.

## Centronics parallel interface

Standard Centronics: host asserts /STROBE to latch a data byte; hardware asserts BUSY; the
firmware reads 0x8000 and pulses **/ACK on PC0** to release the host (details in doc 03). The
150 is parallel-only; the 180si firmware additionally carries a serial/USART path with
baud/parity config (not present as a menu on the 150).

## Print head & engine

| Element | Detail |
|---|---|
| Print head | **12-nozzle thermal inkjet** (HP 51604A-class cartridge), CN4 14-way FFC, +22 V domain |
| Head drivers | IC12 74HC174 latch → IC5/IC6 TD62-series 7-ch darlingtons, +22 V from the "6B09" power hybrid / TR1–3 |
| Carriage motor | 4-phase can stepper (CN5/CN6, "35SI-15D5YE"), cable-drive to carriage |
| Paper-feed motor | 4-phase can stepper (CN7, "4809-B"), geared — **192 steps/inch** at the platen (the 1/192" vertical grain measured on paper) |
| Phase drivers | 2× TD62308AP quad 1.4 A darlingtons (IC10/IC11) — 2 motors × 4 phases |
| Sensors | Photo-interrupters (carriage home + paper-out) conditioned by IC3 dual comparator |
| Rails | +5 V logic · +6 V battery/motor · **+22 V head** (all silkscreened) |

**Print cycle:** the parser pulls bytes from the SRAM ring buffer → per output column writes
a head pattern to the 0x8000 latch (nozzles fire) while IC10/IC11 step the carriage; `ESC J`
feeds paper via the feed stepper at 1/192" steps. M7's on-chip interleave weaves two 8-nozzle
passes (`ESC J 2` then `ESC J 22`) into a 16-row band at true 192 dpi vertical.
