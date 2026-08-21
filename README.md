# DiKon — PCL3 Raster Firmware for the Kodak Diconix 150

**DiKon** (formerly the "Diconix M7" project) is a **from-scratch PCL3 raster interpreter,
written by [RND2 Labs / TheRND2](https://thernd2.com/diconix) in NEC uPD78C10 assembly and
patched into the stock Kodak Diconix 150 firmware.**

The Kodak **Diconix 150** is a battery-powered 12-nozzle thermal inkjet printer from **1986** —
an 8-bit design built around a NEC uPD78C10 and 32 KB of ROM, speaking a fixed Epson/IBM-style
ESC command set. **DiKon** turns it into a modern raster device: any host emitting HP
DeskJet-500-class **PCL3 monochrome raster** (the Windows DeskJet 500 driver, Linux/macOS
Gutenprint `pcl-500`, Android NokoPrint) prints straight to the Diconix with **no PC-side
converter and no driver install** — the whole PCL interpreter lives *in the printer*.

Output: **300 dpi PCL raster** decoded and re-interleaved on-chip to the printer's native
**192 dpi vertical × full-carriage 1152-dot horizontal** grid.

![Example output — RND2 Labs test page rendered from the firmware](docs/images/example_output_rnd2labs.png)

- **Project home:** [thernd2.com/diconix](https://thernd2.com/diconix)
- **Target hardware:** bone-stock Diconix 150, no board modification. Reflash the 27C256
  (or drop in a doubled W27C512) and go.
- **How it ships:** as an **IPS patch of only RND2's own bytes** (~6% of the image) plus a
  self-contained applier — **never** the full ROM (94.4% of the image is Kodak's copyrighted
  code). See **[Legal / Disclaimer](#legal--disclaimer)**.

---

## Quick start (patch your own ROM)

You need a **stock Diconix 150 ROM dump** (read your printer's 27C256 with any EPROM
programmer). Then, with Python 3:

```sh
# recommended build: DiKon v5i (shipping firmware + DiKon self-test banner)
python patch/apply_patch.py your-stock-dump.bin --target v5i -o out/

# plain v5 (stock self-test page)
python patch/apply_patch.py your-stock-dump.bin --target v5 -o out/
```

`apply_patch.py` verifies the stock MD5, applies the patch, verifies the output MD5s, and
writes **both** a 32 KB image (for a 27C256) and the 64 KB doubled image (for a W27C512 /
27C512 drop-in). It refuses to write anything if any checksum is wrong.

Prefer a GUI, or no Python? See the full cross-platform **[Patching Guide](docs/09-patching-guide.md)**
(online browser patchers, Lunar IPS, Floating IPS, MultiPatch).

---

## Repository layout

| Path | What |
|---|---|
| [`patch/`](patch/) | The IPS patches (RND2 bytes only), `apply_patch.py`, and `MD5SUMS.txt` — **the recommended distribution form** |
| [`firmware/`](firmware/) | Prebuilt burn images (contain Kodak code — see legal) |
| [`docs/`](docs/) | Full hardware / firmware / build / driver / patching documentation |
| [`tools/`](tools/) | The self-contained Python builders and small bench `.prn` jobs |
| [`CHANGELOG.md`](CHANGELOG.md) | The milestone & bug narrative, M1 → v5i (DiKon) |

## Documentation

| Doc | Contents |
|---|---|
| [`docs/01-hardware.md`](docs/01-hardware.md) | The board: uPD78C10 CPU, 32K ROM/W27C512, SRAM, the 0x8000 head/data latch, Centronics, print head |
| [`docs/02-memory-map.md`](docs/02-memory-map.md) | Complete ROM + RAM map with code-address evidence — the single most valuable reference |
| [`docs/03-busy-flowcontrol.md`](docs/03-busy-flowcontrol.md) | The Centronics BUSY/ACK mechanism, the read-gate error, and the occupancy throttle |
| [`docs/04-firmware-design.md`](docs/04-firmware-design.md) | How M7 works: parser → column buffers → interleave → walk-back EMIT → throttle, and *why* |
| [`docs/05-disassembly-summary.md`](docs/05-disassembly-summary.md) | Annotated map of the stock firmware's routines by address |
| [`docs/06-build-and-flash.md`](docs/06-build-and-flash.md) | Build (`build_m7dikon_v5i.py`), the emulator rig, and how to flash / verify |
| [`docs/07-driver-compatibility.md`](docs/07-driver-compatibility.md) | Works / blank / ignored / avoid contract, the four knobs, known-good drivers |
| [`docs/08-portability.md`](docs/08-portability.md) | 150 Plus / 180si / 300w — all REBUILD-NEEDED, with per-model blockers |
| [`docs/09-patching-guide.md`](docs/09-patching-guide.md) | **Comprehensive cross-platform patch-application guide** (Python + GUI + online) |
| [`docs/10-legal.md`](docs/10-legal.md) | Copyright posture (94.4% Kodak / 5.6% RND2), ship-the-patch rule, MD5 table |
| [`docs/hub-archive/`](docs/hub-archive/README.md) | Raw, dated RND2 Labs memory-hub engineering notes (53 files), preserved verbatim for provenance — superseded in places by the cleaned `docs/` above |

## What's in the box

- **Patches** ([`patch/`](patch/)): **`d150_dikon_v5i.ips`** (**recommended** — DiKon v5i),
  `d150_m7v5.ips` (plain v5) and `d150_m7v5t.ips` (old custom page — superseded by v5i).
  These contain **only RND2 Labs' own bytes** — no Kodak code. (**v5f is WITHDRAWN** —
  its banner overwrote 0x3000–0x3018, live resident-font glyph cells on real hardware,
  and bricked the printer; see CHANGELOG.)
- **Prebuilt firmware** ([`firmware/`](firmware/)): `d150_dikon_v5i_64K_W27C512.bin`
  (**recommended burn**) and `d150_m7v5_64K_W27C512.bin`, plus the 32 KB
  `d150_dikon_v5i_32K.bin` / `d150_m7v5_32K.bin` (27C256) images. These are the **full assembled images** and are therefore derivative of
  Kodak's firmware — see legal note below and [`firmware/README.md`](firmware/README.md).

### MD5 reference

| Image | Size | MD5 |
|---|---|---|
| **Stock** Diconix 150 ROM (27C256) — *you supply* | 32,768 | `a258fa60ac1611b885fd32aad2dd2b58` |
| **v5i (DiKon), 32 KB (27C256)** | 32,768 | `03a386608973e1c686d49d1ef0439410` |
| **v5i (DiKon), 64 KB doubled (recommended burn)** | 65,536 | `2d0d67cc221731332a82db06d4a3da2d` |
| v5 firmware, 32 KB (27C256) | 32,768 | `fe9215abec1f8c4f4f407867302fa898` |
| v5 firmware, 64 KB doubled (W27C512) | 65,536 | `2f2a10f449f522df2500effe616f5f67` |
| `d150_dikon_v5i.ips` (patch) | 2,096 | `7ba6978f61e21508ec75cc995737f133` |
| `d150_m7v5.ips` (patch) | 1,879 | `b386f7bc3b7409668f4c8d0f171d29f0` |
| `d150_m7v5t.ips` (patch — superseded by v5i) | 2,100 | `faa791217086ea6bb827580111b0b820` |

Windows: `Get-FileHash -Algorithm MD5 <file>` · Linux: `md5sum <file>` · macOS: `md5 <file>`.

---

## Legal / Disclaimer

**Read this before redistributing anything in this repository.**

The assembled DiKon v5i firmware image is **~93.7% unmodified Kodak code** (30,741 of
32,768 bytes are byte-identical to the original; plain v5: 94.4%) and **~6.2% RND2 Labs
code** (2033 bytes: five small patch sites plus the code blob and self-test text at
0x2800–0x2FFA — nothing at or above 0x3000, which is live resident-font space). That split governs how the pieces here may be
shared:

- **The IPS patches (`patch/*.ips`) and all scripts/tools/docs contain _no_ Kodak code** —
  only RND2 Labs' own bytes and the offsets where they belong. These are covered by the repo
  [`LICENSE`](LICENSE) (MIT) and are freely distributable.
- **You must supply your own legally-obtained Diconix 150 ROM dump.** Read it from a printer
  you own with any EPROM programmer. The patch modifies firmware for hardware you own; it does
  not contain and cannot reconstruct Kodak's ROM on its own.
- **The prebuilt `firmware/*.bin` files are the _full assembled image_** and are therefore a
  **derivative of Eastman Kodak Company's copyrighted firmware**. They are provided for
  convenience only. RND2 Labs' added code is a small fraction (~6.3%) of the image, but the
  combined image is still overwhelmingly Kodak's — **redistributing the full image is your
  legal responsibility, not something RND2 Labs grants or advises on.** The **patch is the
  recommended distribution form.**

This is a statement of facts, not legal advice. The reasoning is laid out in
[`docs/10-legal.md`](docs/10-legal.md).

*DiKon firmware, patch tooling and this documentation: © 2026 RND2 Labs (TheRND2,
thernd2.com/diconix). The original ROM contents remain © Eastman Kodak Company and are not
included in the patch or the source tree.*

---

### Suggested GitHub "About"

> DiKon — from-scratch PCL3 raster firmware for the 1986 Kodak Diconix 150, patched into
> stock firmware in uPD78C10 assembly. Print from Windows/Linux/macOS/Android with no driver install.

**Topics / tags:** `dikon` `diconix` `kodak` `pcl` `firmware` `reverse-engineering` `upd78c10`
`retrocomputing` `inkjet` `eprom` `ips-patch` `printer` `assembly`

See [`docs/06-build-and-flash.md`](docs/06-build-and-flash.md) for build/flash and the
repo-setup notes at the bottom of the [Patching Guide](docs/09-patching-guide.md#appendix--git-init--first-commit).
