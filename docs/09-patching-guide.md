# 09 — Cross-Platform Patching Guide

*Part of **DiKon** — PCL3 raster firmware for the Kodak Diconix 150, by RND2 Labs / TheRND2 ([thernd2.com/diconix](https://thernd2.com/diconix)) — see [the repository README](../README.md).
Project: TheRND2 / RND2 Labs, [thernd2.com/diconix](https://thernd2.com/diconix).*

This is the friendly, step-by-step guide to turning **your own** stock Diconix 150 ROM dump
into an M7 firmware image, on **Windows, macOS, or Linux**, with **or without** writing any
code. If you can read one file and check one checksum, you can do this.

**Two ways to patch:**
- **[Method A — `apply_patch.py`](#method-a--apply_patchpy-all-oses-python-3)** (all OSes;
  needs Python 3). Recommended — it verifies every checksum and emits the doubled 64 KB image
  for you.
- **[Method B — a GUI / online IPS patcher](#method-b--gui--online-ips-patchers-no-coding)**
  (no coding). You then verify the MD5 yourself.

Jump to: [Prerequisites](#0-prerequisites-your-stock-rom-dump) ·
[What IPS is](#1-what-ips-is-and-why-we-ship-a-patch-not-a-rom) ·
[Method A](#method-a--apply_patchpy-all-oses-python-3) ·
[Method B](#method-b--gui--online-ips-patchers-no-coding) ·
[After patching](#4-after-patching) ·
[Troubleshooting](#5-troubleshooting) ·
[git init](#appendix--git-init--first-commit)

---

## 0. Prerequisites: your stock ROM dump

**The patch is not a ROM.** It is a small set of RND2 Labs' own bytes plus the offsets where
they belong. To build a working firmware image you must supply a **stock Diconix 150 ROM
dump** — and it has to be the **right** one.

1. **Read your printer's ROM.** Pop the socketed **27C256** EPROM (IC7) out of the Diconix 150
   and read it on any EPROM programmer (TL866 / T48, MiniPro, etc.), or use a known-good dump.
2. **Verify its MD5 is exactly:**

   ```
   a258fa60ac1611b885fd32aad2dd2b58
   ```

   | OS | Command |
   |---|---|
   | Windows (PowerShell) | `Get-FileHash -Algorithm MD5 your-stock-dump.bin` |
   | macOS | `md5 your-stock-dump.bin` |
   | Linux | `md5sum your-stock-dump.bin` |

   If it doesn't match, **stop** — you have the wrong chip, a bad read, or a different model
   (the 150 Plus / 180si / 300w are entirely different code bases; see
   [`08-portability.md`](08-portability.md)). Method A will refuse to run; a GUI tool will
   happily produce a brick.

### 32 KB vs 64 KB — which do I have?

- The Diconix 150's ROM is **32 KB** (32,768 bytes) — a 27C256.
- The recommended replacement, a **W27C512**, is a **64 KB** EEPROM. Because the socket only
  ever addresses one 32 KB half, the 64 KB image is simply the **32 KB image written into both
  halves** ("doubled"). Either half must read identically.
- A dump you were handed might already be a **64 KB doubled** file. That's fine — both `apply_patch.py`
  and any IPS tool handle a doubled stock dump, and the applier auto-detects it.

**Check that a 64 KB dump's two halves are equal** (they must be):

```sh
# Linux/macOS
[ "$(head -c 32768 dump.bin | md5sum)" = "$(tail -c 32768 dump.bin | md5sum)" ] \
  && echo "halves match" || echo "HALVES DIFFER - bad dump"
```
```powershell
# Windows PowerShell
$b=[IO.File]::ReadAllBytes("dump.bin")
$h=[Security.Cryptography.MD5]::Create()
$a=[BitConverter]::ToString($h.ComputeHash($b[0..32767]))
$c=[BitConverter]::ToString($h.ComputeHash($b[32768..65535]))
if($a -eq $c){"halves match"}else{"HALVES DIFFER - bad dump"}
```

`apply_patch.py` does this automatically and uses the first 32 KB half.

---

## 1. What IPS is (and why we ship a patch, not a ROM)

**IPS** (International Patching System) is a tiny, decades-old binary-diff format. An `.ips`
file is just a list of records: *"at offset X, write these N bytes."* Applying it means opening
your base file, overwriting those offsets, and saving.

We ship **only the `.ips` patch** because the assembled firmware is **~93.7% Eastman Kodak
Company's copyrighted code**. The patch contains **only RND2 Labs' own ~6.3%** — the code blob
and five small edits — and none of Kodak's code, so it is freely distributable. You supply the
Kodak part (your own dump), the patch supplies the RND2 part, and they combine **on your
machine**. Full reasoning: [`10-legal.md`](10-legal.md).

**Three patches ship** (pick one):

| Patch | Produces | Self-test page |
|---|---|---|
| **`d150_dikon_v5f.ips`** ⭐ | **DiKon v5f** firmware | **DiKon banner** (recommended) |
| `d150_m7v5.ips` | M7 v5 firmware | stock Kodak |
| `d150_m7v5t.ips` | M7 v5 firmware | old RND2 Labs page — **superseded by v5f** |

All three share the identical, hardware-proven v5 raster print path. The differences are
**data-only self-test changes**: v5f carries the v5u self-test double-wide fix plus the DiKon
banner; v5t is the older custom page, kept for reproducibility (see the CHANGELOG).

---

## Method A — `apply_patch.py` (all OSes, Python 3)

The recommended path. `apply_patch.py` checks the stock MD5, applies the patch, verifies the
output MD5s, and writes **both** a 32 KB image (27C256) and the 64 KB doubled image (W27C512) —
**refusing to write anything if any checksum is wrong.** No third-party libraries.

### Install Python 3 (if you don't have it)

| OS | How | Check |
|---|---|---|
| **Windows** | Install from [python.org/downloads](https://www.python.org/downloads/) (tick *"Add python.exe to PATH"*), or `winget install Python.Python.3.12` | `python --version` |
| **macOS** | Preinstalled as `python3`; or `brew install python` | `python3 --version` |
| **Linux** | Preinstalled on most distros; else `sudo apt install python3` (Debian/Ubuntu) / `sudo dnf install python3` (Fedora) | `python3 --version` |

Any Python **3.x** works.

### Run it

From the repository root (adjust `python` vs `python3` for your OS):

```sh
# recommended: DiKon v5f (v5 print path + DiKon self-test banner)
python patch/apply_patch.py your-stock-dump.bin --target v5f -o out/

# plain v5 (stock self-test page)
python patch/apply_patch.py your-stock-dump.bin --target v5 -o out/
```

Expected output:

```
Target: v5f -- DiKon v5f firmware (v5u code + DiKon self-test banner) -- RECOMMENDED
Stock ROM OK  (MD5 a258fa60ac1611b885fd32aad2dd2b58)
Wrote out/d150_dikon_v5f.bin  (32768 bytes, MD5 494313a16fe9471c500376534f2a86f3)  -- 27C256
Wrote out/d150_dikon_v5f_W27C512.bin  (65536 bytes, MD5 b6d232bc93f8ce8ddb755a38d0553afc)  -- W27C512 (image doubled)
All checksums verified. Done.
```

- `--target` selects which firmware to build: `v5f` (default, recommended), `v5`, or `v5t`. The applier finds the
  matching `.ips` next to itself automatically.
- `-o out/` chooses the output folder (default: current directory).
- `d150_dikon_v5f.bin` → burn to a **27C256**. `d150_dikon_v5f_W27C512.bin` → burn to a **W27C512 /
  27C512**.

If you see `All checksums verified. Done.`, you have a good image — skip to
[After patching](#4-after-patching).

### Verifying the checksums by hand (optional)

`apply_patch.py` already did this, but to confirm independently:

| OS | Command |
|---|---|
| Windows | `Get-FileHash -Algorithm MD5 out\d150_dikon_v5f.bin` |
| macOS | `md5 out/d150_dikon_v5f.bin` |
| Linux | `md5sum out/d150_dikon_v5f.bin` |

Compare against the [MD5 table](#md5-targets-copy-paste).

---

## Method B — GUI / online IPS patchers (no coding)

If you'd rather not touch a command line, any standard IPS patcher works. **Important:** these
generic tools don't know M7's expected checksums, so **you must verify the output MD5 yourself**
(see [Verify](#verify-the-output-md5) below). Also, most GUI tools output a **32 KB** image
(same size as your 32 KB input) — if your programmer needs the **64 KB doubled** image, either
feed the tool a 64 KB doubled stock dump, or just use Method A, which emits the 64 KB image
directly.

### Tool comparison (all verified current, August 2026)

| Tool | OS | Install needed | Notes |
|---|---|---|---|
| **Rom Patcher JS** | Any (web browser) | **None** | Runs entirely **in your browser** — files never leave your machine (client-side). Open source. Best "no install" option. |
| **Lunar IPS (LIPS)** | Windows | Small download | The classic lightweight Windows IPS tool. Apply + create. 64-bit build available. |
| **Floating IPS (Flips)** | Windows, Linux, macOS | Small download | GUI + command line; also on Flathub for Linux. Cross-platform. |
| **MultiPatch** | macOS | Small download | Native macOS app; applies IPS/BPS/UPS/xdelta/etc. |

> Historical note: some older "online IPS patcher" sites (e.g. **romhackplaza.org/patch/**) also
> apply IPS in-browser. They were seen live in August 2026 but **verify availability** yourself
> before relying on one; Rom Patcher JS is the one confirmed client-side and open source here.

### B1 — Rom Patcher JS (online, no install) — easiest for most people

1. Go to **<https://www.marcrobledo.com/RomPatcher.js/>** (source:
   [github.com/marcrobledo/RomPatcher.js](https://github.com/marcrobledo/RomPatcher.js)).
   Patching happens **in your browser** — nothing is uploaded.
2. **ROM file:** choose your **stock Diconix 150 dump** (`your-stock-dump.bin`).
3. **Patch file:** choose **`d150_dikon_v5f.ips`** (or `d150_m7v5.ips`) from this repo's `patch/`
   folder.
4. Click **Apply patch**. It downloads the patched file.
5. **Rename** it clearly (e.g. `d150_dikon_v5f.bin`) and **[verify its MD5](#verify-the-output-md5).**

### B2 — Lunar IPS (LIPS) — Windows

1. Download from FuSoYa's Niche: **<https://fusoya.eludevisibility.org/lips/>**. Unzip.
2. Run `Lunar IPS.exe` → **Apply IPS Patch**.
3. Select **`d150_dikon_v5f.ips`**, then select your **stock dump** as the file to patch.
4. LIPS writes the result in place / alongside. **[Verify the MD5](#verify-the-output-md5).**

### B3 — Floating IPS (Flips) — Windows / Linux / macOS

Download from **<https://github.com/Alcaro/Flips>** (releases; Linux users can also `flatpak
install` from Flathub).

**GUI:** run Flips → **Apply Patch** → pick `d150_dikon_v5f.ips` → pick your stock dump → choose an
output name.

**Command line** (all OSes):
```sh
flips --apply d150_dikon_v5f.ips your-stock-dump.bin d150_dikon_v5f.bin
```
Then **[verify the MD5](#verify-the-output-md5).**

### B4 — MultiPatch — macOS

1. Download from **<https://projects.sappharad.com/multipatch/>** (source:
   [github.com/Sappharad/MultiPatch](https://github.com/Sappharad/MultiPatch)). macOS 10.9+.
2. Open MultiPatch → **Apply Patch** tab.
3. **Patch:** `d150_dikon_v5f.ips`. **File to patch:** your stock dump. Apply.
4. **[Verify the MD5](#verify-the-output-md5).**

### Verify the output MD5

Whatever GUI tool you used, confirm the result against the expected value:

| OS | Command |
|---|---|
| Windows | `Get-FileHash -Algorithm MD5 d150_dikon_v5f.bin` |
| macOS | `md5 d150_dikon_v5f.bin` |
| Linux | `md5sum d150_dikon_v5f.bin` |

#### MD5 targets (copy-paste)

| Image | Size | MD5 |
|---|---|---|
| Stock ROM (input, you supply) | 32,768 | `a258fa60ac1611b885fd32aad2dd2b58` |
| **v5f (DiKon), 32 KB (27C256)** | 32,768 | `494313a16fe9471c500376534f2a86f3` |
| **v5f (DiKon), 64 KB doubled (W27C512)** ⭐ | 65,536 | `b6d232bc93f8ce8ddb755a38d0553afc` |
| v5 firmware, 32 KB (27C256) | 32,768 | `fe9215abec1f8c4f4f407867302fa898` |
| v5 firmware, 64 KB doubled (W27C512) | 65,536 | `2f2a10f449f522df2500effe616f5f67` |
| v5t (superseded), 32 KB (27C256) | 32,768 | `0f5b5b97c71da971344171f2099df137` |
| v5t (superseded), 64 KB doubled (W27C512) | 65,536 | `e90ae2cfd7180c96ed15003a5f794868` |

If your GUI output matches the **32 KB** target but you need a **64 KB** chip, produce the
doubled image with Method A, or duplicate the 32 KB image into a 64 KB file:

```sh
cat d150_dikon_v5f.bin d150_dikon_v5f.bin > d150_dikon_v5f_W27C512.bin   # Linux/macOS
```
```powershell
$b=[IO.File]::ReadAllBytes("d150_dikon_v5f.bin"); [IO.File]::WriteAllBytes("d150_dikon_v5f_W27C512.bin",$b+$b)  # Windows
```

---

## 4. After patching

1. **Confirm the output MD5** matches the [table above](#md5-targets-copy-paste) for your
   target (v5f, v5, or v5t) and chip size.
2. **Doubling for a W27C512.** If your programmer needs 64 KB, use the `*_W27C512.bin` image
   (`apply_patch.py` already wrote it). Confirm **both 32 KB halves are identical** after
   burning.
3. **Burn the EPROM.** Full details in [`06-build-and-flash.md`](06-build-and-flash.md):
   - **27C256** (stock size): burn the 32 KB image directly.
   - **W27C512 / 27C512** (recommended — cheap, EEPROM, zero board mod): burn the **64 KB
     doubled** image. Read it back and MD5-verify against the 64 KB target.
   - Seat the chip carefully (watch for bent pins), matching orientation.
4. **Self-test page (v5f).** Power on holding the panel button to print the self-test. On a
   good v5f burn it prints the **DiKon banner** — **RND2 LABS DiKon M7V5f** (`DiKon` in
   bold double-wide, `M7V5f` bold), **KODAK DICONIX 150, 1986**, the WAS/NOW lines, the
   driver line, and **thernd2.com/diconix** — plus the stock star rows and sliding-ASCII
   head diagnostics — an at-a-glance "good burn" check.
5. **First print / driver setup.** Point a known-good driver at the printer — Windows **HP
   DeskJet 500**; Linux/CUPS & macOS **Gutenprint `pcl-500` @300 dpi**; Android **NokoPrint
   "HP DeskJet 500 (Gutenprint)"**. Use **300×300 dpi, mono**. The full contract (what works,
   what prints blank, what to avoid) is in [`07-driver-compatibility.md`](07-driver-compatibility.md).
   Try the bench job [`../tools/bench/diconix_tiny_1band.prn`](../tools/bench/diconix_tiny_1band.prn)
   first — it prints in seconds and tells a good burn from a bad one fast.

---

## 5. Troubleshooting

| Symptom | Cause & fix |
|---|---|
| **`stock ROM MD5 mismatch`** (Method A) / patched image looks wrong | Your input isn't the exact stock Diconix **150** ROM. Re-read the chip; confirm `a258fa60…`. A 150 Plus / 180si / 300w dump is a **different code base** — the patch won't apply meaningfully (see [`08-portability.md`](08-portability.md)). |
| **Patch "won't apply" / tool errors** | Wrong base ROM or wrong region/model, or you selected the ROM and patch in the wrong slots. IPS tools blindly overwrite offsets, so a wrong base yields a bad image with **no error** — always verify the output MD5. |
| **Programmer wants 64 KB but I have a 32 KB image** | Use the `*_W27C512.bin` doubled image (Method A emits it), or duplicate the 32 KB image into a 64 KB file (see the `cat`/PowerShell one-liners above). |
| **Burned a 64 KB chip; prints stock-looking behavior or "eats the job silently"** | Half-select fault — the two 32 KB halves aren't identical, so the socket may be addressing an unpatched half. Re-verify **both halves match** and reburn. |
| **Garbage characters / stray glyphs on the page** | Almost always a **driver** issue, not the burn. Use a mono DeskJet 500 / Gutenprint `pcl-500` / generic PCL4-mono driver at **300 dpi**; avoid color DeskJet 500C/550C drivers and PCL5/HP-GL2. See [`07-driver-compatibility.md`](07-driver-compatibility.md). |
| **First page mis-parses, then self-heals** | The **first-byte-loss race**: the host fired the instant the port opened while the printer was mid-init, dropping the leading `ESC`. **Release the job only when the printer is idle/ready.** Operational, not a firmware bug. |
| **Whole job consumed, nothing prints, printer wedges until power-cycle** | That is the retired **v3d/v3e leading-CR wedge** — do **not** burn those images. Use v5f / v5 (the shipping firmware). |

---

## Appendix — `git init` + first commit

To publish this tree as a GitHub repository:

```sh
cd dikon-firmware
git init
git add -A
git commit -m "Diconix 150 M7 PCL raster firmware — patch, tools, docs (RND2 Labs)"
git branch -M main
git remote add origin git@github.com:<you>/dikon-firmware.git
git push -u origin main
```

The [`.gitignore`](../.gitignore) already excludes build artifacts, `__pycache__`, emulator
binaries and locally-built `*.bin` (the two curated `firmware/*.bin` are force-added).

**Suggested GitHub "About":**

> From-scratch PCL3 raster front-end for the 1986 Kodak Diconix 150, patched into stock
> firmware in uPD78C10 assembly. Print from Windows/Linux/macOS/Android with no driver install.

**Topics / tags:** `diconix` `kodak` `pcl` `firmware` `reverse-engineering` `upd78c10`
`retrocomputing` `inkjet` `eprom` `ips-patch` `printer` `assembly`
