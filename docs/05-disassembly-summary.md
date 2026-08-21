# 05 — Stock Firmware Disassembly Summary

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
An annotated address map of the **stock** Kodak firmware, enough to navigate the 696 KB
`diconix-150-full-disassembly.dasm`. Addresses verified in the unstubbed emulator rig
(`dico_audit2`) and cross-checked against hub notes.*

CPU: uPD78C10. Watch for the 78C10 idioms: `CALT n` (call vector at 0x0080+n&0x3E),
`SKIT F1` (skip if INTF1 = /STROBE), `SKN CY`, `GTI/LTI/EQI` (skip-if-compare), 16-bit `EA`
ops (`DMOV`, `DADD`, `DSUB`, `DSLL`), `MVIW VV:xx,n` (write working-page 0xC1xx).

## Boot / reset / init
| Addr | Routine |
|---|---|
| 0x0000 | Reset dispatch (opcode `0xBA` leads the boot table) |
| 0x0080–0x00BF | **CALT vector table** (see doc 02 for decoded entries) |
| 0x0136 | calls self-test entry (0x0744) |
| 0x015A / 0x015D | power-on self-test trigger: `ONI PB,$40` (button held) → `MVIW VV:2E,$01` |
| 0x0272 | receive path drives Port C (`ORI PC,$04`) — part of the BUSY handshake |

## Centronics producer / ring / consumer  (doc 03)
| Addr | Routine |
|---|---|
| **0x05E9** | producer (enqueue): `SKIT F1` → read 0x8000 → store to ring; `CALT-84` path |
| 0x0609 | enqueue tail — **M7 patch site** (`JMP THR`) |
| **0x0610** | stock ring-full flag set: `MVIW VV:C8,$01` |
| 0x0617 / 0x0618 | count path: `CALT $009A` (read 0x8000), `INRW VV:E7` |
| 0x0624 | **dequeue** front-end (pull one byte from ring) |
| 0x0644 | consume tail — **M7 patch site** (`JMP DTHR`) |
| 0x0648 / 0x067F | stock consume tail / helper |
| 0x065A–0x0661 | stock C8-clear + ACK (only when WP==RP genuinely full) |
| **0x2029** | getbyte (`CALT $0082`) — the top-level byte fetch used everywhere |
| 0x222E | second producer site (`SKIT F1`, count path) |
| $D309 (WP) / $D30B (RP) | ring pointers; ring 0xD30D–0xDE0C |

## Handshake / head / data latch
| Addr | Routine |
|---|---|
| **0x1817** | /ACK pulse on PC0 (release host); reached via `CALT $0080` |
| **0x1A29** | read 0x8000 Centronics data latch (via `CALT $009A`) |
| **0x1A2E** | `MOV ($8000),A` — write head latch (fire nozzles) |

## ESC + control dispatch  (doc 04 hooks live here)
| Addr | Routine |
|---|---|
| 0x191B | control-code dispatch (chars 0x08–0x1B) → TABLE 0x1928 |
| **0x1928** | dispatch table base; entry = `0x1928 + 2×char` |
| 0x1950 | ESC handler entry |
| **0x195D / 0x1960** | guarded ESC dispatch entry (`LTI $7B/RET`, `GTI $20/RET`) — M7's resync target |
| **0x196A** | ESC dispatch TABLE; ignore handler = **0x1A1E** |
| — control targets | BS 0x1D90, HT 0x1D1E, LF 0x1B72, VT 0x1BE4, FF 0x1BBE, CR 0x1B48, SO 0x1A6D, SI 0x1A7E, DC1 0x1A8C, DC3 0x1A90, CAN 0x1A94, ESC 0x1950 |

### Stock ESC handler table (entry = 0x1928 + 2×char)
```
ESC ! =0x1DB9  # =0x1DDB  * =0x1E37  - =0x1A9E  / =0x1CB5  0 =0x1B39
    1 =0x1B3B  2 =0x1B3E  3 =0x1B46  4 =0x1AAA  5 =0x1AB2  6 =0x1E99
    7 =0x1EAA  : =0x1A83  < =0x1EB2  = =0x1DDD  > =0x1DE8  ? =0x1DFD
    @ =0x1F16  A =0x1B28  B =0x1CD2  C =0x1C5C  D =0x1D66  E =0x1ABA
    F =0x1AC2  G =0x1ACA  H =0x1ACE  I =0x1EB6  J =0x1BAE  K =0x1E1A
    L =0x1E1C  M =0x1A87  N =0x1C92  O =0x1CAC  Q =0x1FF2  R =0x1EDF
    S =0x1A4C  T =0x1A56  U =0x1AD2  W =0x1A5B  Y =0x1E1E  Z =0x1E20
    \ =0x1E7A  ^ =0x1E53  _ =0x1F03  b =0x1CC5  i =0x1EF2  l =0x1FD6
    p =0x1AE0  t =0x1B24  x =0x1AEA  z =0x1E2F
```
On the plain 150, `ESC & ' ( )` (0x26–0x29) are **absent → ignore (0x1A1E)**, which is why
M7 can freely repoint `&`/`(` at SWALLOW and `*` at M7STAR.

## Text / control handlers
| Addr | Routine |
|---|---|
| 0x1B48 | CR handler → `CALT $BA` (0x1B4F) "print line now"; 0x1B55 `ONIW VV:A6,$80` (motion check), 0x1B59 pend |
| 0x1B72 | LF handler |
| 0x1BBE | FF handler (page eject) |
| 0x1B4F | print-line-now flush (via CALT $BA) |
| 0x0B3E / 0x0B5B / 0x0B9E | stock per-byte processor / pacing / classifier (D251 classes) |
| 0x0BB9 | glyph render path (what leaked bytes print through) |

## ESC L / J graphics + feed
| Addr | Routine |
|---|---|
| **0x1E1C** | ESC L head-latch column loader (also 0x1F1A) |
| 0x1F24 | ESC L pre-load flush (`CALT $BA`) |
| 0x1F8F | park: `MVIW VV:70,$04; RET` (segment aborts here if a print is pending) |
| 0x1F29 | resume (print epilogue path; count/pos saved at C1AB/C1AD) |
| **0x1BAE** | ESC J feed handler |
| **0x1B8E** | feed converter: ×2/3 with mod-3 remainder accumulator (VV:28) |
| 0x1E1A | ESC K graphics |

## Print engine / motion / timing
| Addr | Routine |
|---|---|
| 0x0C64 / 0x0CE3 | line print / engine |
| 0x0C81 | print-done full-clear of VV:A6 |
| 0x0CA4 | print epilogue → resume (0x1F29) |
| 0x0D35 / 0x0D44 | carriage-motion kick |
| 0x1915 / 0x1916 | timing/delay spin (rig fast-forwards this) |
| 0x1A3D | VV:57 wait (rig breaker) |
| 0x02B3 | carriage/paper sensor busy-loop (where a stock ROM parks in the sensor-less rig) |

## Self-test  (doc 06)
| Addr | Routine |
|---|---|
| 0x0744 | self-test state-1 setup |
| 0x075B / 0x075E | load `LXI HL,$07F9` (script ptr → 0xC130), `LXI DE,$0820` (text ptr → 0xC132) |
| **0x07F9** | 39-byte command SCRIPT (`01`=print seg, `03 n c`=repeat, `02 x`=sliding-ASCII diag, `FF FF`=end) |
| **0x0820** | five `0xFF`-terminated TEXT segments; region ends hard at 0x0881 |
| 0x1B24 | ESC `t` handler — also reaches the self-test |

## Resident data (reclaimed by M7)
| Addr | What |
|---|---|
| **0x2800–0x7FFF** | dot-matrix font bitmaps (~22.5 KB); **no code < 0x2800 references it** → M7's blob home |
| 0x2D00–0x2FFF | glyph-like data (350/768 bytes nonzero) — also unreferenced (blob cap raised to 0x3000) |
