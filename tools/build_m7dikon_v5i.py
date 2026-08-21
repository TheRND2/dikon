# ============================================================================
# DiKon v5i (2026-08-18) = v5u CODE (byte-identical blob + hooks) + the DiKon
# banner CLIPPED to fit entirely below 0x3000.  URGENT regression fix: v5f
# (text 0x2F29-0x3018) BRICKED real hardware (constant BUSY on every
# interface, crash/reset loop every few seconds, garbage when briefly
# stable); v5u (identical code, text <=0x2FFF) printed fine.
#
# ROOT CAUSE (settled 2026-08-18, see DIKON_V5G_FIX.md): 0x3000-0x3018 is
# LIVE resident-font glyph storage reached only by COMPUTED addressing:
#   - font parameter pointer table @0x0AFF (8 entries, LDEAX (HL+A) @0x0ADA)
#     -> 7-byte blocks @0x0B0F/0x0B16/0x0B1D/0x0B24 holding the font BASES
#     AS DATA: 0x2D61(stride 21, quality classes 0/4/5), 0x3C8E(21, cl.1),
#     0x5AE8(24, cl.2), 0x24B5(12, cl.3/6/7); block copied to 0xC194
#     (BLOCK @0x0AE2), glyph ptr = base + stride*index -> $C183 @0x0BC7.
#   - 0x2D61-font cells overlapping the v5f overwrite: '@' (last byte
#     @0x3000), 'A' (WHOLE cell 0x3001-0x3015 -- stock bytes there decode as
#     the 7-column x 3-byte 'A' bitmap), 'B' (first 3 bytes @0x3016+);
#     0x24B5-font cells 240-242 (0x2FF5-0x3018) also overlap.
#   The bases are data bytes, not instruction operands -> invisible to the
#   dasm operand scan; the rig only ever exercised the 0x3C8E/0x5AE8
#   quality, so read-watch=0 was a statement about the rig's quality
#   selection, not about the ROM.  The LXI DE,$3000 @0x046E is genuinely a
#   NUMERIC bound (sensor/ADC calib: EA=((C18E)+(C190))/2-0xD86|0xCFF,
#   DLT vs 0x3000 -> INRW VV:8D overflow flag, SHLD $D305) -- NOT a pointer.
# RULE (permanent): 0x2F29-0x2FFF is the text ceiling; NOTHING may be
# placed at >=0x3000.  This build asserts it three ways.
#
# BANNER: same seven lines + identical DW/bold title structure as v5f
# (DW "DiKon" 5 glyphs inside the stock 7-glyph envelope, bold
# "DiKon M7V5i"), stream clipped 240 -> 210 B: indents 4->2 spaces,
# "150, 1988" -> "150 1988", "WAS: Epson text, 96dpi" -> "WAS: Epson
# 96dpi", "300dpi in, 192x1152 out" -> "300dpi -> 192x1152", "Driver: HP DeskJet 500" ->
# "Driver: HP DJ500".  Fits 0x2F29-0x2FFA, 5 B spare 0x2FFB-0x2FFF.
# ============================================================================
# (v5f header preserved below for provenance)
# ============================================================================
# DiKon v5f (2026-08-17) = v5u CODE (byte-identical blob + hooks) + the new
# RND2 Labs / DiKon self-test banner, with the bold+double-wide title restored
# SAFELY.  Project renamed "DiKon" (RND2 Labs / TheRND2, thernd2.com/diconix).
#
# Title "RND2 LABS  DiKon M7V5f": DOUBLE-WIDE on "DiKon" only (5 glyphs, inside
# the stock hardware-proven 7-glyph "DICONIX" DW envelope; the v5t failure was
# a 14-position DW run), BOLD on the whole title (advance/extent neutral --
# 0x0C48 doubles on VV:78 bit1 only).  Text region 0x2F29-0x3017 (extends 24 B
# into the 0x3000-0x30FF window, verified free by dasm scan + runtime
# read-watch; see DIKON_V5F_CHANGES.md).  Validated by the STRICT dot-cell rig
# dico_dikon_selftest (trap on render-path writes in [0xCD00..0xD2FF]):
# v5t control FAILS inside 'FIRMWARE', v5u/v5f PASS.  All v5/v5u CODE bytes
# byte-identical (data-only change); print-path regression emit-identical.
# ============================================================================
# (v5u header preserved below for provenance)
# M7 v5u (2026-08-17) = v5t self-test text, GLYPH-CORRUPTION FIX (data-only).
# Root cause: the v5t title 'M7 FIRMWARE v5' was framed bold + DOUBLE-WIDE
#   (ESC E / ESC W1 ... ESC F / ESC W0).  Double-wide is the only attribute
#   that DOUBLES the per-char horizontal advance (stock 0x0C48: OFFIW VV:78,$02
#   / ADD A,A).  The RND2 title is 12 glyphs / 14 double-wide positions -- ~2x
#   the stock 'DICONIX' (7) it replaced -- and starts further left (after an
#   11-char prefix vs the stock 20), driving the doubled dot-advance well past
#   the stock's proven extent -> on real hardware the text cell/line dot buffer
#   is driven past its safe extent and characters past that point (reached
#   partway through 'F IRMWARE') fetch/emit wrong glyphs, with knock-on
#   corruption in 'other areas'.  The unstubbed emulator renders the stream
#   state-clean (all terminators, ESC attributes balanced, every per-glyph mode
#   already exercised by proven-good stock content) -- the defect is a physical
#   double-wide overflow the emulator's forgiving RAM model cannot show.
# FIX: render the title in NORMAL weight (drop ESC E/F bold AND ESC W1/W0
#   double-wide).  Same words, same layout; only the encoding changes.  Every
#   banner char now prints via the single-width path proven safe by the stock
#   body text and the sliding-ASCII diagnostic rows.  All v5 CODE bytes and the
#   M7 blob remain byte-identical to v5/v5t (data-only).  See TESTPAGE_v5u_FIX.md.
# ============================================================================
# M7 v5 (2026-08-17) = v4b + THREE Gutenprint-compatibility fixes (driver:
# Gutenprint pcl-500 "HP DeskJet 500", the engine NokoPrint/Android runs).
# Validated against real rastertogutenprint.5.3 output (5.3.3) and the
# print-pcl.c source.  v4b (hardware-proven base) byte-intent preserved
# except the three changes below.
#
# V5 CHANGE A -- GENERALIZED UNKNOWN-GROUP PARAMETER CONSUMPTION.
#   v4b's CLS whitelist {b,c,p,r,t,v} RETurned immediately for any other
#   group char, leaving the parameters on the stream to leak into the text
#   path.  Gutenprint pcl-500 at 300 dpi emits ESC*o2Q (shingling) and
#   ESC*o5D (depletion): v4b printed the 4 garbage glyphs "2Q5D" on every
#   page -- the real-hardware garbage source for NokoPrint's DJ500 driver.
#   v5: ANY CLS in 0x60..0x7A runs the standard parameter loop (signs,
#   16-bit digits, lowercase-continue / uppercase-final, 8-param budget,
#   ESC-resync) with no-op dispatch.  CLS outside 0x60..0x7A still RETs
#   immediately -- the garbage-rejection property is retained.
#
# V5 CHANGE B -- UNKNOWN-GROUP BINARY-PAYLOAD SAFETY (final W/V => DISCARD).
#   With change A alone, a final 'W'/'V' on a non-b group (e.g. ESC*g14W
#   Configure Raster Data, ESC*o3W driver config, ESC*v6W RTL config --
#   all emitted by Gutenprint for OTHER pcl models a user might pick) would
#   no-op the terminator but leak the binary payload.  v5 DISPATCH: CLS not
#   in {r,b} and FINF==1 and CC in {W,V} -> DISCARD exactly NPAR16 bytes
#   (count-based: embedded 0x1B cannot resync).  Leak-free for every
#   parameterized group Gutenprint can emit.
#
# V5 CHANGE C -- (b,Y) BLANK-LINE VERTICAL ADVANCE.
#   Gutenprint pcl-500 (PCL_PRINTER_BLANKLINE) compresses runs of blank
#   rows into ESC*b<n>Y.  v4b no-op'd it: all blank gaps collapsed (top
#   margin vanished, layout squashed).  v5 (b,Y) final: loop NPAR16 times
#   over the same 'adv' cadence a rendered row takes (SUB/ROWK advance,
#   EMIT+CLEARCOLS at band boundaries).  Columns are blank, so v4b's
#   variable EMIT turns whole blank bands into the 8-byte fast quiet feed.
#   Consumes no stream bytes -> cannot wedge; 16-bit count honored.
#   Lowercase 'y' (parameter-continue) stays a no-op, like 'w'.
#
# MODE 3 (delta row) DECISION: NOT IMPLEMENTED, deliberately.  Gutenprint's
# print-pcl.c contains no delta-row encoder at all: the only writefuncs are
# pcl_mode0/pcl_mode2, chosen once at job start ("\033*b2M" when
# PCL_PRINTER_TIFF, else "\033*b0M"); pcl-500 has PCL_PRINTER_TIFF => mode 2
# always.  Census of real rastertogutenprint pcl-500 output (300/150/draft)
# confirms: zero *b3M, zero mode-3 rows.  Unsupported modes keep the v4b
# guarantee: consumed count-based, printed blank, never garbage, never wedge.
# (Seedless delta decode over our OR-accumulating column buffers would also
# be semantically WRONG -- 'unchanged' delta bytes equal the previous row,
# but our vertical-band OR already contains the previous row's ink, so only
# rows identical-or-additive would render correctly; rows that CLEAR pixels
# cannot be expressed.  A correct decode needs a full seed-row buffer
# (up to 2000 B by NPARCAP) which does not exist in verified-free RAM.)
# ---------------------------------------------------------------------------
# M7 v4b = v4a + TWO refinements.  v4a (hardware-proven base:
# full width 1152 + (r,B) end-of-job flush) is byte-intent preserved except:
#
# CHANGE 1 -- HEAD-TRAVEL OPTIMIZATION: VARIABLE-LENGTH EMIT.
#   v4a EMIT always wrote 2360 B/band (2 passes x (6 ESC L segs of 1152 data
#   + CR + ESC J)), sweeping the full carriage even for blank regions.
#   v4b EMIT, per band:
#     - SCANPASS: for each pass (COLSA then COLSB) walk the 144 8-byte column
#       groups and find the LAST group containing any nonzero byte -> LG
#       (1..144 = groups to emit; 0 = pass fully blank).
#     - Emit ESC L segments only up to and including the last inked group
#       (segment loop unchanged: <=28 groups (224 data B) per ESC L, final
#       segment may be short).  LG==0 -> NO ESC L at all for that pass; the
#       CR + ESC J are ALWAYS emitted so vertical cadence is exactly v4a's
#       (ESC J 2 + ESC J 22 per band, total feed per band identical).
#     - PASSBYTES computes the pass byte count FIRST:
#         LG==0 : 4                      (CR + 3-byte ESC J)
#         LG>0  : 4*ceil(LG/28) + 8*LG + 4
#       TOTB (16-bit) = sum of both passes: min 8 (blank band), max 2360.
#     - EMIT walks RP back exactly TOTB bytes (16-bit WB16 counter; v4a's
#       8-bit 236x10 loop cannot express variable counts), then writes
#       exactly TOTB bytes.  THRESH=400 invariant unchanged (max still 2360:
#       400+2360 <= 2816).  Scan runs BEFORE the engine-idle wait and DI, so
#       the DI window only grows by the walk loop bookkeeping.
#   The (r,B) flush path calls the same EMIT and gets trimming for free.
#   A fully blank band (both passes blank) emits 8 bytes: CR,ESC J 2,CR,
#   ESC J 22 -> blank paragraph gaps become a fast quiet feed, no sweeps.
#
# CHANGE 2 -- UNKNOWN-COMPRESSION-MODE SAFETY.
#   (b,M) still accepts and stores NPAR16<=3 (unchanged).  Modes actually
#   decoded are 0 (raw) and 2 (PCL TIFF/RLE).  Mode 3 = delta row (NokoPrint's
#   DJ500 driver emits it) previously fell into the mode-2 RLE branch ->
#   garbage on paper (real hardware report).  v4b: PROCESS_ROW checks
#   MODEV in {0,2} at entry; any other value (1,3, or dirty-RAM garbage)
#   -> CALL DISCARD (consume-and-discard exactly NPAR16=NREM16 bytes, no
#   column writes, no leak -- count-based, so 0x1B bytes inside the data
#   cannot resync) -> JMP adv (SUB/ROWK advance normally, vertical spacing
#   stays sane, band EMITs still fire -- blank).  Unsupported modes print
#   blank, never garbage, never wedge.  Mode recovery: a following *b2M
#   section parses normally.  NokoPrint's generic PCL4 driver is the
#   supported path; real mode-3 delta support would need a capture (out of
#   scope for v4b).
#
# Everything else byte-intent identical to v4a (see block below).
# ---------------------------------------------------------------------------
# M7 v4a = v4 + (r,B) end-raster FLUSH of the partial band (hardware-proven).
# M7 v4  = hardware-proven v3f widened to FULL CARRIAGE 1152 cols:
#   buffers 0xC300-0xCBFF, OUTW=1152, GSCALE/SUBSCALE 2, SEGREM=144 groups,
#   walk-back exactly 2360, THRESH=400.  v3f content preserved: 16-bit
#   NPAR16/NREM16 parser, RLE clamped to NREM16, hardening (CLS whitelist,
#   (b,M) NPAR16<=3, 8-param cap, (b,V) discard, ESC-resync via 0x195D),
#   PBIT limit fix (LDED CBPLIM value compare), EMIT engine-idle guard
#   (VV:A6.80), NO leading CR, THR/DTHR occupancy throttle.  Blob cap 0x3000.
# ============================================================================
import os,json
ORG=0x2800
MODEV=0xDE18;ROWK=0xDE19;SUB=0xDE1A;CLS=0xDE1B;NPAR=0xDE1C;CC=0xDE1D;TMP=0xDE1E;TBIT=0xDE1F
CBP=0xDE20;CBPLIM=0xDE22;G=0xDE24;V3=0xDE25;NREM=0xDE26;CNT=0xDE27;CCNT=0xDE28;BOUT=0xDE29;KVAR=0xDE2A
CPL=0xDE2C;SEG=0xDE2E;SEGC=0xDE2F;SEGREM=0xDE30;CPCNT=0xDE31;WLKCNT=0xDE32;RWPL=0xDE34
# ---- v3e 16-bit vars in verified-free RAM 0xC269-0xC2FF (unchanged) ----
NPAR16=0xC269   # /0xC26A
NREM16=0xC26B   # /0xC26C
T16   =0xC26D   # /0xC26E
PARCNT=0xC26F
FINF  =0xC270
# ---- v4b: variable-EMIT scratch in the same verified-free low block ----
LGA   =0xC271   # last inked group count, pass A (0..144)
LGB   =0xC272   # last inked group count, pass B
TOTB  =0xC273   # /0xC274  16-bit computed band byte total (8..2360)
WB16  =0xC275   # /0xC276  16-bit walk-back down-counter
GIDX  =0xC277   # SCANPASS current group index
LGT   =0xC278   # SCANPASS last-inked-group accumulator
PBIN  =0xC279   # PASSBYTES input LG
HDRB  =0xC27A   # PASSBYTES header+overhead accumulator (4+4*nseg)
RPTR=0xD30B;QSTART=0xD30D;QEND=0xDE0D
# ---- v4: full-width buffers in verified-free 0xC300-0xCBFF ----
OUTW=1152
COLSA=0xC300;COLSB=0xC780;COLSEND=0xCC00
THRESH=400      # ring 2816 - MAX walkback 2360 = 456 cap; 400 leaves 56 margin
NPARCAP=2000    # rows declared larger than this are consumed-and-discarded
DISPENT=0x195D  # stock dispatcher guarded entry (LTI 7B/RET, GTI 20/RET, table)
# ---- v4 cadence/emit constants ----
SEGGROUPS=144            # 8-byte groups per pass = 1152 data bytes max
SEGMAX=28                # ESC L segment cap in groups (224 data bytes)
PASSB=6*4+OUTW+1+3       # full pass: 24 hdr + 1152 data + CR + ESC J n = 1180
WALK_MAX=2*PASSB         # 2360 = maximum possible band (both passes full)
WALK_MIN=8               # blank band: 2 x (CR + ESC J) = 2 x 4
GSCALE=2;SUBSCALE=2      # v4 scale intent: 2 input dots/rows per output col/row
# ================= build-time sanity guards =================
assert COLSB==COLSA+OUTW and COLSEND==COLSB+OUTW, "buffer window inconsistent"
assert COLSEND<=0xCC00, "COLSEND beyond verified-free window"
_lowvars=[NPAR16,NPAR16+1,NREM16,NREM16+1,T16,T16+1,PARCNT,FINF,
          LGA,LGB,TOTB,TOTB+1,WB16,WB16+1,GIDX,LGT,PBIN,HDRB]
assert len(set(_lowvars))==len(_lowvars), "low-var overlap"
for _v in _lowvars: assert 0xC269<=_v<COLSA, "16-bit var outside verified-free low range"
for _v in _lowvars+[COLSA,COLSEND-1]:
    assert not (0xCC00<=_v<=0xCD07) and _v<0xCD08, "low-block allocation hits 0xCC00-0xCD07 margin / stock vars >=0xCD08"
# (0xDE18-0xDE35 scratch + ring ptrs are the v3f hardware-proven set above ring
#  end 0xDE0D -- inherited unchanged, deliberately NOT subject to the 0xCD08 rule.)
assert THRESH+WALK_MAX <= 2816-56, "throttle does not protect the max walk-back"
# ---- v4b accounting self-check: the asm's byte formula (PASSBYTES threshold
# adds) and the asm's segment loop (min(SEGREM,28) per ESC L) must agree for
# EVERY possible LG, and the extremes must be 4 (blank pass) / 1180 (full).
def _pass_bytes(lg):                       # what PASSBYTES computes
    if lg==0: return 4
    hdr=8+4*sum(1 for t in (28,56,84,112,140) if lg>t)   # 4 fixed + 4*nseg
    return hdr+8*lg
for _lg in range(0,SEGGROUPS+1):
    if _lg: assert _pass_bytes(_lg)==4*((_lg+27)//28)+8*_lg+4, "hdr thresholds wrong @%d"%_lg
    _rem=_lg; _wrote=0                     # what the EMIT_SEGS loop writes
    while _rem: _s=min(SEGMAX,_rem); _wrote+=4+8*_s; _rem-=_s
    _wrote+=4                              # CR + ESC J
    assert _wrote==_pass_bytes(_lg), "segment loop != PASSBYTES @%d"%_lg
assert _pass_bytes(0)==4 and _pass_bytes(SEGGROUPS)==PASSB
assert 2*_pass_bytes(SEGGROUPS)==WALK_MAX==2360 and 2*_pass_bytes(0)==WALK_MIN==8
class Asm:
    def __init__(s): s.b=bytearray(); s.lab={}; s.fix=[]
    def L(s,n): s.lab[n]=ORG+len(s.b)
    def db(s,*x): s.b.extend(x)
    def _lab(s,l): s.fix.append((len(s.b),l)); s.db(0,0)
    def ret(s): s.db(0xB8)
    def getbyte(s): s.db(0x81)
    def mvia(s,v): s.db(0x69,v&0xff)
    def sta(s,ad): s.db(0x70,0x79,ad&0xff,ad>>8)
    def lda(s,ad): s.db(0x70,0x69,ad&0xff,ad>>8)
    def ldaw(s,off): s.db(0x01,off&0xff)          # LDAW VV:off  (V-page 0xC1xx)
    def mviw(s,off,v): s.db(0x71,off&0xff,v&0xff) # MVIW VV:off,imm
    def lxh(s,v): s.db(0x34,v&0xff,v>>8)
    def lxh_lab(s,l): s.db(0x34); s._lab(l)
    def lxe(s,v): s.db(0x44,v&0xff,v>>8)
    def lxd(s,v): s.db(0x24,v&0xff,v>>8)          # LXI D,imm16
    def lhld(s,ad): s.db(0x70,0x3F,ad&0xff,ad>>8)
    def shld(s,ad): s.db(0x70,0x3E,ad&0xff,ad>>8)
    def lded(s,ad): s.db(0x70,0x2F,ad&0xff,ad>>8) # LDED addr16 (DE <- (addr))
    def sded(s,ad): s.db(0x70,0x2E,ad&0xff,ad>>8) # SDED addr16 ((addr) <- DE)
    def dne(s): s.db(0x74,0xEF)
    def dmov_ea_hl(s): s.db(0xA7)                 # EA <- HL
    def dmov_ea_de(s): s.db(0xA6)                 # EA <- DE
    def dmov_de_ea(s): s.db(0xB6)                 # DE <- EA
    def dsll_ea(s): s.db(0x48,0xA4)               # EA <<= 1
    def dcxd(s): s.db(0x23)                       # DCX DE
    def dsub_ea_de(s): s.db(0x74,0xE6)            # EA -= DE (CY on borrow)
    def dadd_ea_de(s): s.db(0x74,0xC6)            # EA += DE
    def dgt_ea_de(s): s.db(0x74,0xAE)             # skip next if EA > DE
    def skncy(s): s.db(0x48,0x1A)                 # skip next if CY==0
    def pushd(s): s.db(0xB2)
    def popd(s): s.db(0xA2)
    def ldax(s): s.db(0x2B)
    def stax(s): s.db(0x3B)
    def staxi(s): s.db(0x3D)
    def inxh(s): s.db(0x32)
    def sui(s,v): s.db(0x66,v&0xff)
    def ani(s,v): s.db(0x07,v&0xff)
    def addab(s): s.db(0x60,0xC2)
    def oraab(s): s.db(0x60,0x9A)
    def movba(s): s.db(0x1A)
    def slla(s): s.db(0x48,0x25)
    def inra(s): s.db(0x41)
    def dcxh(s): s.db(0x33)
    def pushh(s): s.db(0xB3)
    def poph(s): s.db(0xA3)
    def di(s): s.db(0xBA)
    def ei(s): s.db(0xAA)
    def lti(s,v): s.db(0x37,v&0xff)
    def gti(s,v): s.db(0x27,v&0xff)
    def eqi(s,v): s.db(0x77,v&0xff)
    def nei(s,v): s.db(0x67,v&0xff)
    def jmpabs(s,ad): s.db(0x54,ad&0xff,ad>>8)     # JMP absolute ROM addr
    def call(s,l): s.db(0x40); s._lab(l)
    def jmp(s,l): s.db(0x54); s._lab(l)
    def resolve(s):
        b=bytearray(s.b)
        for off,l in s.fix: adr=s.lab[l]; b[off]=adr&0xff;b[off+1]=adr>>8
        return bytes(b)
a=Asm()
# ============ M7_STAR (v3e hardened 16-bit PCL parameterized parser) ============
# ESC + '*' already consumed by the stock dispatcher.  Skip semantics:
#   LTI imm: skip next if A < imm    GTI imm: skip next if A > imm
#   EQI imm: skip next if A == imm   NEI imm: skip next if A != imm
a.L('M7STAR')
a.getbyte(); a.sta(CLS)                    # group char
# v5 CHANGE A: any lowercase group char 0x60..0x7A runs the parameter loop
# (dispatch only acts on r/b; everything else is consumed no-op, so *o2Q,
# *o5D, *o1d2Q etc. can never leak parameter bytes to the text path).
# CLS outside 0x60..0x7A still RETs immediately (garbage rejection kept).
a.lda(CLS)
a.lti(0x60)                                # skip next if CLS < 0x60
a.jmp('cls_ge60')                          # executed when CLS >= 0x60
a.ret()                                    # CLS < 0x60 -> reject, consume nothing more
a.L('cls_ge60')
a.lda(CLS)
a.gti(0x7A)                                # skip next if CLS > 0x7A
a.jmp('clsok')                             # executed when CLS <= 0x7A
a.ret()                                    # CLS > 0x7A -> reject
a.L('clsok')
a.mvia(8); a.sta(PARCNT)                   # (iii) 8-parameter budget per sequence
a.L('par')                                 # ---- one parameter per pass ----
a.lda(PARCNT); a.nei(0)
a.ret()                                    # budget exhausted -> RET
a.lda(PARCNT); a.sui(1); a.sta(PARCNT)
a.mvia(0); a.sta(NPAR16); a.sta(NPAR16+1)  # NPAR16 = 0 (both bytes)
a.getbyte(); a.sta(CC)
a.lda(CC); a.eqi(0x2B); a.jmp('chkm')      # '+' -> fall (consume sign)
a.getbyte(); a.sta(CC); a.jmp('dig')
a.L('chkm')
a.lda(CC); a.eqi(0x2D); a.jmp('dig')       # '-' -> fall (consume sign; magnitude only)
a.getbyte(); a.sta(CC)
a.L('dig')
a.lda(CC); a.lti(0x30); a.jmp('dhi')       # <0x30 -> skip -> term
a.jmp('term')
a.L('dhi')
a.lda(CC); a.gti(0x39); a.jmp('isd')       # >0x39 -> skip -> term
a.jmp('term')
a.L('isd')                                 # NPAR16 = NPAR16*10 + digit (16-bit)
a.lda(CC); a.sui(0x30); a.sta(T16)
a.mvia(0); a.sta(T16+1)
a.lded(NPAR16)                             # DE = N
a.dmov_ea_de()                             # EA = N
a.dsll_ea()                                # EA = 2N
a.dsll_ea()                                # EA = 4N
a.dadd_ea_de()                             # EA = 5N
a.dsll_ea()                                # EA = 10N
a.lded(T16)                                # DE = digit
a.dadd_ea_de()                             # EA = 10N + digit
a.dmov_de_ea()                             # DE = EA
a.sded(NPAR16)
a.getbyte(); a.sta(CC); a.jmp('dig')
a.L('term')                                # CC = parameter/terminator char
a.lda(CC); a.nei(0x1B); a.jmp('resync')    # raw ESC in parameter position -> resync
a.lda(CC); a.lti(0x60); a.jmp('mlow')      # >=0x60 -> mlow
a.jmp('chkfin')                            # <0x60 -> final-range check
a.L('mlow')
a.lda(CC); a.gti(0x7A); a.jmp('islow')     # <=0x7A -> lowercase parameter char
a.ret()                                    # 0x7B..0xFF: unexpected -> done
a.L('islow')
a.lda(CC); a.sui(0x20); a.sta(CC)          # P -> uppercase equivalent
a.mvia(0); a.sta(FINF)                     # (iv) parameter char: FINF=0
a.call('DISPATCH')
a.jmp('par')                               # combined sequence: next parameter
a.L('chkfin')
a.lda(CC); a.lti(0x40); a.jmp('ge40')      # >=0x40 -> ge40
a.ret()                                    # <0x40 (control/unexpected) -> done
a.L('ge40')
a.lda(CC); a.gti(0x5E); a.jmp('isfin')     # <=0x5E -> final terminator
a.ret()                                    # 0x5F -> done
a.L('isfin')
a.mvia(1); a.sta(FINF)                     # (iv) final char: FINF=1
a.call('DISPATCH')
a.ret()                                    # uppercase terminator: sequence complete
a.L('resync')                              # ESC seen mid-sequence: re-enter dispatcher
a.getbyte()                                # A = command char after the ESC
a.jmpabs(DISPENT)                          # guarded stock entry 0x195D (bounds-checked)
# ---- DISPATCH: act on (CLS, CC=uppercase param char, NPAR16, FINF) ----
a.L('DISPATCH')
a.lda(CLS); a.nei(0x72); a.jmp('d_grpR')   # 'r'
a.lda(CLS); a.nei(0x62); a.jmp('d_grpB')   # 'b'
# v5 CHANGE B: non-r/b group with a FINAL W or V terminator carries a binary
# payload of NPAR16 bytes (*g14W CRD, *o3W driver cfg, *v6W RTL cfg, ...).
# Consume-and-discard it (count-based; embedded 0x1B cannot resync).
a.lda(FINF); a.nei(1)
a.jmp('d_unkF')                            # final terminator -> payload check
a.ret()                                    # parameter char on unknown group: no-op
a.L('d_unkF')
a.lda(CC); a.nei(0x57); a.jmp('DISCARD')   # 'W' -> eat NPAR16 bytes
a.lda(CC); a.nei(0x56); a.jmp('DISCARD')   # 'V' -> eat NPAR16 bytes
a.ret()                                    # other terminators: no payload, no-op
a.L('d_grpR')
a.lda(CC); a.nei(0x41); a.jmp('d_rA')      # (r,A) reset
a.lda(CC); a.nei(0x42); a.jmp('d_rB')      # (r,B) end raster -> flush partial band
a.ret()
a.L('d_rA')
a.mvia(0); a.sta(ROWK); a.sta(SUB); a.call('CLEARCOLS'); a.ret()
# ---- v4a: (r,B) FLUSH (unchanged; EMIT is now variable-length -> the flush
# band is trimmed for free).  ROWK|SUB==0 -> band boundary, stay a no-op. ----
a.L('d_rB')
a.lda(ROWK); a.movba()                     # B = ROWK
a.lda(SUB); a.oraab()                      # A = SUB|ROWK  (0 iff both 0)
a.nei(0)                                   # skip RET if A != 0
a.ret()                                    # both 0: exact band boundary -> no-op
a.call('EMIT')
a.call('CLEARCOLS')
a.mvia(0); a.sta(ROWK); a.sta(SUB)
a.ret()
a.L('d_grpB')
a.lda(CC); a.nei(0x4D); a.jmp('d_bM')      # (b,M) mode
a.lda(CC); a.nei(0x57); a.jmp('d_bW')      # (b,W) row data
a.lda(CC); a.nei(0x56); a.jmp('d_bV')      # (b,V) plane data
a.lda(CC); a.nei(0x59); a.jmp('d_bY')      # v5: (b,Y) blank raster lines
a.ret()
# ---- v5 CHANGE C: (b,Y) = NPAR16 blank raster lines.  Each blank line takes
# exactly the cadence of a rendered row: CALL 'adv' (SUB/ROWK++, EMIT +
# CLEARCOLS at band boundaries -- every exit path of 'adv' is a RET, so it is
# callable).  Columns stay blank -> whole blank bands emit the 8-byte quiet
# feed.  Uses NREM16 as the 16-bit down-counter (PROCESS_ROW/DISCARD are not
# active here).  Consumes no stream bytes -> terminates deterministically. ----
a.L('d_bY')
a.lda(FINF); a.nei(1)
a.jmp('d_bY2')                             # final Y -> advance
a.ret()                                    # lowercase y: parameter-continue, no action
a.L('d_bY2')
a.lded(NPAR16); a.sded(NREM16)             # NREM16 = blank-line count (16-bit)
a.L('d_bYl')
a.call('NREMZ'); a.nei(0); a.jmp('d_bYd')  # NREM16==0 -> done
a.call('adv')                              # one blank row of vertical cadence
a.call('NREMDEC'); a.jmp('d_bYl')
a.L('d_bYd'); a.ret()
a.L('d_bM')                                # (ii) mode only when NPAR16 <= 3
a.lda(NPAR16+1); a.nei(0)
a.jmp('d_bM2')                             # hi==0 -> maybe
a.ret()                                    # hi!=0 -> no-op
a.L('d_bM2')
a.lda(NPAR16); a.gti(3)
a.jmp('d_bM3')                             # lo<=3 -> accept & STORE (0..3)
a.ret()                                    # lo>3 -> no-op (mode-poison immunity)
a.L('d_bM3')
a.lda(NPAR16); a.sta(MODEV); a.ret()       # 1/3 stored too; PROCESS_ROW gates them
a.L('d_bW')
a.lda(FINF); a.nei(1)
a.jmp('d_bW2')                             # final W -> consumes data
a.ret()                                    # lowercase w: parameter-continue, NO data
a.L('d_bW2')
a.lded(NPAR16); a.dmov_ea_de(); a.lxd(NPARCAP)
a.dgt_ea_de()                              # skip next if NPAR16 > 2000
a.jmp('d_bW3')                             # <=2000 -> render
a.jmp('DISCARD')                           # >2000 -> leak hazard: consume-and-discard
a.L('d_bW3')
a.call('PROCESS_ROW'); a.ret()
a.L('d_bV')
a.lda(FINF); a.nei(1)
a.jmp('DISCARD')                           # final V: consume-and-discard NPAR16 bytes
a.ret()                                    # lowercase v: parameter-continue, NO data
# ---- 16-bit helpers ----
a.L('NREMZ')                               # A = NREMlo|NREMhi  (A==0 iff NREM16==0)
a.lda(NREM16); a.movba(); a.lda(NREM16+1); a.oraab(); a.ret()
a.L('NREMDEC')                             # NREM16--
a.lded(NREM16); a.dcxd(); a.sded(NREM16); a.ret()
a.L('DISCARD')                             # consume exactly NPAR16 bytes, render nothing
a.lded(NPAR16); a.sded(NREM16)
a.L('disc_l')
a.call('NREMZ'); a.nei(0); a.jmp('disc_d') # NREM16==0 -> done
a.getbyte(); a.call('NREMDEC'); a.jmp('disc_l')
a.L('disc_d'); a.ret()
# ================= PROCESS_ROW (16-bit NREM16, RLE clamped; OUTW=1152) =======
# v4b: MODEV gate AT ENTRY.  Only modes 0 (raw) and 2 (RLE) are decoded; any
# other stored mode (1, 3=delta row, dirty-RAM garbage) -> consume-and-discard
# exactly NPAR16 bytes (count-based DISCARD: no column writes, no text-path
# leak, embedded 0x1B cannot resync) then JMP adv so SUB/ROWK advance normally
# and vertical spacing stays exactly as if the row had rendered (blank).
a.L('PROCESS_ROW')
a.lda(MODEV); a.eqi(0); a.jmp('pr_nm0')    # !=0 -> check 2
a.jmp('pr_ok')                             # mode 0: decode
a.L('pr_nm0')
a.lda(MODEV); a.eqi(2); a.jmp('pr_bad')    # !=2 (and !=0) -> unsupported
a.jmp('pr_ok')                             # mode 2: decode
a.L('pr_bad')
a.call('DISCARD')                          # eat NPAR16 bytes, render nothing
a.jmp('adv')                               # cadence advances (EMIT at band end ok)
a.L('pr_ok')
a.lda(ROWK); a.ani(1); a.eqi(0); a.jmp('useB')   # even -> useA
a.lxh(COLSA); a.shld(CBP); a.lxh(COLSA+OUTW); a.shld(CBPLIM); a.jmp('pbit')
a.L('useB')
a.lxh(COLSB); a.shld(CBP); a.lxh(COLSB+OUTW); a.shld(CBPLIM)
a.L('pbit')
a.lxh_lab('BIT16'); a.lda(ROWK); a.sta(TMP)
a.L('bw'); a.lda(TMP); a.nei(0); a.jmp('bwd'); a.inxh(); a.lda(TMP); a.sui(1); a.sta(TMP); a.jmp('bw')
a.L('bwd'); a.ldax(); a.sta(TBIT)
a.mvia(0); a.sta(G); a.sta(V3)
a.lded(NPAR16); a.sded(NREM16)             # NREM16 = NPAR16 (16-bit)
a.lda(MODEV); a.eqi(0); a.jmp('prm2')      # mode0 -> fall (gate guarantees 0 or 2)
a.L('prm0')
a.call('NREMZ'); a.nei(0); a.jmp('adv')
a.getbyte(); a.sta(BOUT); a.call('FEED8'); a.call('NREMDEC'); a.jmp('prm0')
a.L('prm2')
a.call('NREMZ'); a.nei(0); a.jmp('adv')
a.getbyte(); a.sta(CNT); a.call('NREMDEC')
a.lda(CNT); a.nei(128); a.jmp('prm2')      # ==128 nop
a.lda(CNT); a.gti(128); a.jmp('plit')      # <128 literal ; >128 rep (fall)
a.call('NREMZ'); a.nei(0); a.jmp('adv')    # rep data byte must not cross row end
a.getbyte(); a.sta(BOUT); a.call('NREMDEC')
a.lda(CNT); a.sui(1); a.sta(KVAR)
a.L('prl'); a.call('FEED8')
a.lda(KVAR); a.inra(); a.jmp('prlc'); a.jmp('prm2')   # skip-on-carry -> prm2
a.L('prlc'); a.sta(KVAR); a.jmp('prl')
a.L('plit')
a.lda(CNT); a.inra(); a.sta(CCNT)
a.L('pll'); a.lda(CCNT); a.nei(0); a.jmp('prm2')
a.call('NREMZ'); a.nei(0); a.jmp('adv')    # literal run crossing row end -> clamp
a.getbyte(); a.sta(BOUT); a.call('NREMDEC'); a.call('FEED8')
a.lda(CCNT); a.sui(1); a.sta(CCNT); a.jmp('pll')
a.L('adv')
a.lda(SUB); a.inra(); a.sta(SUB); a.eqi(SUBSCALE); a.ret()   # SUB++; !=2 -> ret
a.mvia(0); a.sta(SUB)
a.lda(ROWK); a.inra(); a.sta(ROWK); a.eqi(16); a.ret() # ROWK++; !=16 -> ret
a.mvia(0); a.sta(ROWK)
a.call('EMIT')
a.call('CLEARCOLS')
a.ret()
# ================= FEED8 =================
a.L('FEED8')
for b in range(8):
    a.lda(BOUT); a.ani(0x80>>b); a.call('PBIT')
a.ret()
# ================= PBIT =================
# v3e FIX kept: at-limit compares HL against the CBPLIM *value* (LDED CBPLIM),
# not the address; columns beyond OUTW=1152 are genuinely discarded.
a.L('PBIT')
a.eqi(0); a.mvia(1)
a.movba(); a.lda(V3); a.oraab(); a.sta(V3)
a.lda(G); a.inra(); a.sta(G); a.eqi(GSCALE); a.ret()
a.lhld(CBP); a.lded(CBPLIM); a.dmov_ea_de(); a.dne(); a.jmp('pb_atlim')
a.lda(V3); a.eqi(0); a.jmp('pb_or')
a.L('pb_adv')
a.lhld(CBP); a.inxh(); a.shld(CBP); a.mvia(0); a.sta(V3); a.sta(G); a.ret()
a.L('pb_or')
a.lhld(CBP); a.ldax(); a.movba(); a.lda(TBIT); a.oraab(); a.stax(); a.jmp('pb_adv')
a.L('pb_atlim')
a.mvia(0); a.sta(V3); a.sta(G); a.ret()
# ================= CLEARCOLS (exactly 0xC300-0xCBFF) =================
a.L('CLEARCOLS')
a.mvia(0); a.lxh(COLSA)
a.L('ccl'); a.lxe(COLSEND); a.dne(); a.jmp('ccd')
a.stax(); a.inxh(); a.jmp('ccl')
a.L('ccd'); a.ret()
# ================= SCANPASS (v4b) ============================================
# In: HL = pass base (COLSA or COLSB).  Out: A = LG = index+1 of the LAST
# 8-byte group containing any nonzero byte (1..144), 0 if the pass is blank.
# Walks all 144 groups forward, ORing each group's 8 bytes; HL ends at base
# +1152.  Uses GIDX/LGT + A/B/HL only (EMIT-time scratch, parser not active).
a.L('SCANPASS')
a.mvia(0); a.sta(LGT); a.sta(GIDX)
a.L('sc_g')
a.mvia(0); a.movba()                       # B = accumulator = 0
for _ in range(8):
    a.ldax(); a.oraab(); a.movba(); a.inxh()   # B |= [HL++]
a.nei(0)                                   # skip next if group inked
a.jmp('sc_ni')                             # blank group
a.lda(GIDX); a.inra(); a.sta(LGT)          # inked: LGT = GIDX+1
a.L('sc_ni')
a.lda(GIDX); a.inra(); a.sta(GIDX)
a.eqi(SEGGROUPS); a.jmp('sc_g')            # loop while GIDX != 144
a.lda(LGT); a.ret()
# ================= PASSBYTES (v4b) ===========================================
# In: A = LG for one pass.  Adds the pass's exact emit byte count to TOTB:
#   LG==0 : 4                      (CR + ESC J)
#   LG>0  : 4 + 4*ceil(LG/28) + 8*LG
# nseg via thresholds: ceil(LG/28) = 1 + [LG>28]+[LG>56]+[LG>84]+[LG>112]+
# [LG>140]  (LG<=144).  Verified against the segment loop for all LG at build.
a.L('PASSBYTES')
a.sta(PBIN)
a.nei(0)                                   # skip next if LG != 0
a.jmp('pb_blank')
a.mvia(8); a.sta(HDRB)                     # 4 fixed + 4 (first segment hdr)
for thr in (28,56,84,112,140):
    a.lda(PBIN); a.gti(thr)                # skip next if LG > thr
    a.jmp('pb_s%d'%thr)                    # LG <= thr: no extra segment
    a.lda(HDRB); a.inra(); a.inra(); a.inra(); a.inra(); a.sta(HDRB)  # +4 (no carry: <=28)
    a.L('pb_s%d'%thr)
a.lda(PBIN); a.sta(T16); a.mvia(0); a.sta(T16+1)
a.lded(T16); a.dmov_ea_de()
a.dsll_ea(); a.dsll_ea(); a.dsll_ea()      # EA = LG*8
a.lda(HDRB); a.sta(T16); a.mvia(0); a.sta(T16+1)
a.lded(T16); a.dadd_ea_de()                # EA = LG*8 + 4 + 4*nseg
a.dmov_de_ea(); a.sded(T16)                # T16 = pass bytes
a.jmp('pb_add')
a.L('pb_blank')
a.mvia(4); a.sta(T16); a.mvia(0); a.sta(T16+1)
a.L('pb_add')
a.lded(TOTB); a.dmov_ea_de(); a.lded(T16); a.dadd_ea_de()
a.dmov_de_ea(); a.sded(TOTB)               # TOTB += pass bytes
a.ret()
# ================= EMIT (v4b: VARIABLE length) ===============================
# 1) Scan both passes (before the idle wait / DI: buffers cannot change under
#    us -- single-threaded, ISRs never touch 0xC300-0xCBFF).
# 2) TOTB = exact byte total (8..2360) computed BEFORE any ring mutation.
# 3) Engine-idle guard (VV:A6.80) then DI, walk RP back EXACTLY TOTB bytes
#    (16-bit WB16 down-counter; ring wrap identical to v4a's bk1), then write
#    exactly TOTB bytes via WRB.  RWPL ends at the old RP by construction.
# Stream: [SEGS(A) if LGA>0], CR, ESC J 2, [SEGS(B) if LGB>0], CR, ESC J 22.
# Vertical cadence per band is byte-identical to v4a; only ESC L trimming
# differs, and the renderer/hardware paints only data sent.
def bk1():
    a.dcxh(); a.lxe(QSTART-1); a.dne(); a.lxh(QEND-1)
a.L('EMIT')
a.mvia(0); a.sta(TOTB); a.sta(TOTB+1)
a.lxh(COLSA); a.call('SCANPASS'); a.sta(LGA); a.call('PASSBYTES')
a.lxh(COLSB); a.call('SCANPASS'); a.sta(LGB); a.call('PASSBYTES')
# v3f guard kept: wait for engine idle before injecting the band.  A6 bit7 =
# motion in flight; host is THR-throttled meanwhile; spinning here is safe
# flow control.  (Spin target is emw, NOT the EMIT entry: scan runs once.)
a.L('emw'); a.ldaw(0xA6); a.ani(0x80); a.eqi(0x00); a.jmp('emw')
a.di()
a.lhld(RPTR)
a.lded(TOTB); a.sded(WB16)                 # WB16 = TOTB
a.L('wlk')
a.lda(WB16); a.movba(); a.lda(WB16+1); a.oraab()
a.nei(0); a.jmp('wlkd')                    # WB16==0 -> done
bk1()                                      # HL back one ring slot (with wrap)
a.lded(WB16); a.dcxd(); a.sded(WB16)       # WB16--
a.jmp('wlk')
a.L('wlkd')
a.shld(RPTR); a.shld(RWPL)
a.lda(LGA); a.sta(SEGREM)                  # pass A: LGA groups (0 -> no ESC L)
a.lxh(COLSA); a.shld(CPL); a.call('EMIT_SEGS')
a.mvia(0x0D); a.call('WRB')
a.mvia(0x1B); a.call('WRB'); a.mvia(0x4A); a.call('WRB'); a.mvia(0x02); a.call('WRB')  # ESC J 2
a.lda(LGB); a.sta(SEGREM)                  # pass B: LGB groups
a.lxh(COLSB); a.shld(CPL); a.call('EMIT_SEGS')
a.mvia(0x0D); a.call('WRB')
a.mvia(0x1B); a.call('WRB'); a.mvia(0x4A); a.call('WRB'); a.mvia(0x16); a.call('WRB')  # ESC J 22
a.ei(); a.ret()
a.L('EMIT_SEGS')                # v4b: SEGREM preset by caller (0..144 groups)
a.L('es_l')
a.lda(SEGREM); a.nei(0); a.jmp('es_done')  # SEGREM==0 -> nothing (blank pass)
a.lda(SEGREM); a.gti(28); a.jmp('es_small')
a.mvia(28); a.sta(SEG); a.jmp('es_hdr')
a.L('es_small'); a.lda(SEGREM); a.sta(SEG)
a.L('es_hdr')
a.lda(SEG); a.slla(); a.slla(); a.slla(); a.sta(SEGC)
a.mvia(0x1B); a.call('WRB'); a.mvia(0x4C); a.call('WRB'); a.lda(SEGC); a.call('WRB'); a.mvia(0); a.call('WRB')
a.lda(SEGC); a.sta(CPCNT)
a.L('es_cp')
a.lda(CPCNT); a.nei(0); a.jmp('es_next')
a.lhld(CPL); a.ldax(); a.inxh(); a.shld(CPL); a.call('WRB')
a.lda(CPCNT); a.sui(1); a.sta(CPCNT); a.jmp('es_cp')
a.L('es_next')
a.lda(SEGREM); a.gti(28); a.jmp('es_zero')
a.lda(SEGREM); a.sui(28); a.sta(SEGREM); a.jmp('es_l')
a.L('es_zero'); a.mvia(0); a.sta(SEGREM); a.jmp('es_l')
a.L('es_done'); a.ret()
a.L('WRB')
a.pushh(); a.lhld(RWPL); a.staxi(); a.lxe(QEND); a.dne(); a.lxh(QSTART); a.shld(RWPL); a.poph(); a.ret()
# ================= SWALLOW (consume ESC& / ESC( params up to UPPERCASE terminator) ======
# GTI imm = skip next instruction if A > imm.
#   byte <= 0x40          : GTI 0x40 does NOT skip -> JMP SWALLOW (loop)
#   0x41 <= byte <= 0x5A  : GTI 0x40 skips the JMP; GTI 0x5A does NOT skip -> RET
#   byte >  0x5A          : GTI 0x40 skips; GTI 0x5A skips the RET -> JMP SWALLOW (loop)
# Desk-check: 0x40 loops, 0x41 rets, 0x5A rets, 0x5B loops.  A = terminator on RET.
a.L('SWALLOW')
a.getbyte(); a.sta(TMP)
a.lda(TMP); a.gti(0x40)
a.jmp('SWALLOW')            # executed when A <= 0x40
a.lda(TMP); a.gti(0x5A)
a.ret()                     # executed when 0x41 <= A <= 0x5A  (terminator)
a.jmp('SWALLOW')            # executed when A > 0x5A
# ================= THR (occupancy throttle, patched in at 0x0609) ====================
# Entry: via JMP from 0x0609 in the stock enqueue tail. HL = WP (just SHLDed),
# byte already stored, A = stored byte. Replays the displaced LDED $D30B.
# THRESH=400 (ring 2816 - MAX walk-back 2360 = 456 cap, 56 margin).
a.L('THR')
a.lded(RPTR)                # DE = RP            (displaced stock instruction)
a.pushd()                   # save RP
a.dmov_ea_hl()              # EA = WP
a.dsub_ea_de()              # EA = WP - RP  (CY set if WP < RP)
a.skncy()                   # no borrow -> skip the wrap fix
a.jmp('thr_wrap')
a.L('thr_cmp')
a.lxd(THRESH-1)             # DE = 399
a.dgt_ea_de()               # skip next if EA > 399  (i.e. occ >= 400)
a.jmp('thr_ok')             # occ < 400 -> leave C8 alone
a.mviw(0xC8,1)              # occ >= 400 -> VV:C8=1 (withhold ACK; host waits)
a.L('thr_ok')
a.popd()                    # DE = RP again (stock 0x060D does DMOV EA,DE)
a.jmpabs(0x060D)            # resume stock: DMOV EA,DE/DNE EA,HL/(MVIW C8,1)/CALT 0080/MVI A,1/RET
a.L('thr_wrap')
a.lxd(2816)                 # ring size
a.dadd_ea_de()              # EA += 2816  (mod-2816 correction)
a.jmp('thr_cmp')
# ================= DTHR (dequeue-side throttle clear, patched in at 0x0644) ==========
# Entry: via JMP from 0x0644 in the stock consume tail (0x0636..0x0659).
# HL = new RP (post wrap), DE = WP (loaded at 0x062D and untouched since),
# consumed byte already STAWed to VV:75.  Replays the displaced SHLD $D30B.
# If VV:C8==1 and occ=(WP-RP) mod 2816 <= 399: MVIW C8,0 + CALT($0080) ACK
# (identical order to the stock full-clear at 0x065E/0x0661).
a.L('DTHR')
a.shld(RPTR)                # (displaced stock instruction) commit new RP
a.db(0x75,0xC8,0x01)        # EQIW VV:C8,01  - skip next if C8==1
a.jmp('dthr_out')           # C8 clear -> nothing to do
a.pushd()                   # save WP
a.db(0xA6)                  # DMOV EA,DE   EA = WP
a.db(0x74,0xE7)             # DSUB EA,HL   EA = WP - RP  (CY if borrow)
a.skncy()
a.jmp('dthr_wrap')
a.L('dthr_cmp')
a.lxd(THRESH-1)             # DE = 399
a.dgt_ea_de()               # skip next if EA > 399 (still at/above threshold)
a.jmp('dthr_clr')           # occ <= 399 -> clear + re-ACK
a.popd()                    # still throttled: DE=WP back
a.jmp('dthr_out')
a.L('dthr_clr')
a.popd()                    # DE=WP back
a.mviw(0xC8,0)              # VV:C8 = 0
a.db(0x80)                  # CALT($0080) -> $1817 ACK pulse (C8 now clear)
a.L('dthr_out')
a.jmpabs(0x0648)            # resume stock consume tail (CALL 067F/MVI A,1/.../RET)
a.L('dthr_wrap')
a.lxd(2816)
a.dadd_ea_de()
a.jmp('dthr_cmp')
a.L('BIT16'); a.db(0x80,0x80,0x40,0x40,0x20,0x20,0x10,0x10,0x08,0x08,0x04,0x04,0x02,0x02,0x01,0x01)
blob=a.resolve(); Lb=a.lab
stock=bytearray(open('diconix-150-rom.bin','rb').read())
assert len(stock)==0x8000
stock[ORG:ORG+len(blob)]=blob
# blob cap 0x3000: verified clean (V3E_CHANGES.md; zero stock refs 0x2D00-0x2FFF)
assert ORG+len(blob)<0x3000, "blob too large"
# no blob label may leave the ROM blob window (belt-and-braces for guard 1)
for _n,_ad in Lb.items(): assert ORG<=_ad<0x3000, "label %s outside blob window"%_n
# ---- ESC* (0x197C) -> M7STAR ----
assert (stock[0x197C]|(stock[0x197D]<<8))==0x1E37
stock[0x197C]=Lb['M7STAR']&0xff; stock[0x197D]=Lb['M7STAR']>>8
# ---- ESC& (0x1974) and ESC( (0x1978) -> SWALLOW.  0x1970 (ESC'$') stays STOCK. ----
assert (stock[0x1974]|(stock[0x1975]<<8))==0x1A1E
stock[0x1974]=Lb['SWALLOW']&0xff; stock[0x1975]=Lb['SWALLOW']>>8
assert (stock[0x1978]|(stock[0x1979]<<8))==0x1A1E
stock[0x1978]=Lb['SWALLOW']&0xff; stock[0x1979]=Lb['SWALLOW']>>8
assert (stock[0x1970]|(stock[0x1971]<<8))==0x1A1E   # ESC'$' left stock (v3a bug fixed)
# ---- resync entry sanity: 0x195D LTI A,$7B / RET ; 0x1960 GTI A,$20 / RET ----
assert stock[0x195D]==0x37 and stock[0x195E]==0x7B and stock[0x195F]==0xB8, "0x195D not stock LTI/RET"
assert stock[0x1960]==0x27 and stock[0x1961]==0x20 and stock[0x1962]==0xB8, "0x1960 not stock GTI/RET"
# ---- v3a GATES REMOVED: producer sites must remain stock ----
assert stock[0x05EF]==0x48 and stock[0x05F0]==0x43 and stock[0x05F1]==0xB8, "05EF not stock"
assert stock[0x222E]==0x48 and stock[0x222F]==0x43 and stock[0x2230]==0x54 \
   and stock[0x2231]==0x91 and stock[0x2232]==0x06, "222E not stock"
# ---- THROTTLE: replace LDED $D30B @0x0609 (70 2F 0B D3) with JMP THR + NOP ----
assert stock[0x0609]==0x70 and stock[0x060A]==0x2F and stock[0x060B]==0x0B and stock[0x060C]==0xD3, \
   "0x0609 not stock LDED $D30B"
assert stock[0x060D]==0xA6 and stock[0x060E]==0x74 and stock[0x060F]==0xEF, "0x060D not stock DMOV/DNE"
assert stock[0x0610]==0x71 and stock[0x0611]==0xC8 and stock[0x0612]==0x01 and stock[0x0613]==0x80, \
   "0x0610 not stock MVIW C8/CALT"
stock[0x0609]=0x54; stock[0x060A]=Lb['THR']&0xff; stock[0x060B]=Lb['THR']>>8; stock[0x060C]=0x00  # JMP THR ; NOP
# ---- THROTTLE CLEAR: replace SHLD $D30B @0x0644 (70 3E 0B D3) with JMP DTHR + NOP ----
assert stock[0x0644]==0x70 and stock[0x0645]==0x3E and stock[0x0646]==0x0B and stock[0x0647]==0xD3, \
   "0x0644 not stock SHLD $D30B"
assert stock[0x0648]==0x40 and stock[0x0649]==0x7F and stock[0x064A]==0x06, "0x0648 not stock CALL 067F"
assert stock[0x062D]==0x70 and stock[0x062E]==0x2F and stock[0x062F]==0x09 and stock[0x0630]==0xD3, \
   "0x062D not stock LDED $D309 (DE=WP assumption)"
stock[0x0644]=0x54; stock[0x0645]=Lb['DTHR']&0xff; stock[0x0646]=Lb['DTHR']>>8; stock[0x0647]=0x00  # JMP DTHR ; NOP
# ============================================================================
# v5t TEST-PAGE PATCH (data-only; every v5 code byte identical, blob identical)
# ----------------------------------------------------------------------------
# Self-test page (buttons held at power-on: 0x015A ONI PB,$40 low -> 0x015D
# MVIW VV:2E,$01; also ESC-command path 0x1B24).  Engine (all stock, verified
# against the full disassembly):
#   0x0744  state-1 setup:  0x075B LXI HL,$07F9 (script) -> (0xC130)
#                           0x075E LXI DE,$0820 (text)   -> (0xC132)
#   script @0x07F9 (39 B, UNTOUCHED): op 01=print one 0xFF-terminated text
#     segment; op 03 n c = repeat char c n+1 times (star rows, 0x2A x66);
#     op 02 x = sliding-ASCII head-diagnostic row (6 of them); FF FF = end.
#   text  @0x0820: 5 x FF-terminated segments, region ends hard at 0x0881
#     (code, CALLed from 0x0136) -> only 97 bytes there, too small.
# v5t therefore RELOCATES the text stream to the verified-free ROM window
# right after the blob (0x2800-0x2FFF blob window; 0x2D00-0x2FFF has zero
# stock refs per V3E_CHANGES.md) and repoints ONE operand: the imm16 of
# LXI DE at 0x075E.  The old block 0x0820-0x0880 stays byte-identical (dead).
# Star rows and sliding-ASCII diagnostics are script-driven and unchanged.
ESCB=b'\x1b'
orig=bytes(open('diconix-150-rom.bin','rb').read())
# ---- original-byte assertions (stock self-test engine must be exactly this) ----
assert orig[0x07F9:0x0820]==bytes.fromhex(
    '010003092003412a010003102001000309200341 2a 0100 0200 0201 0202 0220 0280 02a0 0100 ffff'.replace(' ','')), \
    "stock self-test SCRIPT @0x07F9 unexpected"
S1=b'\r\n\n'+ESCB+b'x\x01\xff'                       # seg1: spacing + quality 1
S2=b'\r\n'+ESCB+b'x\x02\xff'                         # seg2: CRLF + quality 2
S3=(b'INK JET PRINTER     '+ESCB+b'x\x01'+ESCB+b'E'+ESCB+b'W1'+b'DICONIX'
    +ESCB+b'x\x02'+ESCB+b'F'+ESCB+b'W0'+b'     A KODAK COMPANY\r\n'+ESCB+b'x\x01'+b'\xff')
S4=b'\r\n\n\n\n\xff'                                 # seg4: CRLF + 3 blank lines
S5=ESCB+b'x\x01'+ESCB+b'T\x12\r\x0c\xff'             # seg5: quality/pitch + CR + FORM FEED
assert orig[0x0820:0x0881]==S1+S2+S3+S4+S5, "stock self-test TEXT block @0x0820 unexpected"
assert stock[0x0820:0x0881]==orig[0x0820:0x0881], "text block must remain stock in v5t image"
# ---- new page text: segments 1,2,4,5 VERBATIM stock; only seg3 (the text) new ----
# DiKon v5f banner (2026-08-17).  Title "DiKon M7V5f": DOUBLE-WIDE restored on
# "DiKon" ONLY (5 glyphs -- inside the stock hardware-proven 7-glyph "DICONIX"
# DW run; the v5t failure was a 14-position DW run), BOLD on the whole title
# (advance- and extent-neutral: 0x0C48/0x0C2C/0x0DDA double on VV:78 bit1
# (double-wide) ONLY; bold bit0 never touches the advance, and the 0x0E7D
# double-strike writes land inside the same per-column cell slot).
# Budget arithmetic (verified in the dico_dikon_selftest strict rig):
#   pitch: VV:99=0x50=80 units = VV:97=0x20=32 buffer bytes per char; DW x2.
#   title line = 17 script spaces (544 B) + "RND2 LABS  " (11ch, 352 B)
#              + DW "DiKon" (5ch, 320 B) + bold " M7V5f" (6ch, 192 B)
#              = 1408 B from cell 0xC268 -> last write ~0xC7E7 + <=31 B overhang;
#   buffer ends 0xCCFF (stock clear extent 0xCD0F; first live var 0xCD18):
#   headroom >= 1304 B.  End position 3520 units << 6480-unit stock clamp.
NSEG3=(b'RND2 LABS  '
       +ESCB+b'x\x01'                               # NLQ quality for the title
       +ESCB+b'E'+ESCB+b'W1'                        # bold on, double-wide on
       +b'DiKon'
       +ESCB+b'W0'                                  # double-wide off (5-glyph run)
       +b' M7V5i'
       +ESCB+b'F'                                   # bold off
       +ESCB+b'x\x02'+b'\r\n'                       # body quality
       # v5i: release year corrected 1988 -> 1986 (Rob 2026-08-18: the
       # Diconix 150 was released in 1986 -- enforce everywhere); body
       # indents 2 -> 1 space (-6 B) so the stream ends <= 0x2FF4, the
       # METAL-PROVEN v5u extent (0x2FF5+ = f24B5 cell 240, virgin in
       # every burn that ever worked; v5g wrote 6 bytes into it).
       +b' KODAK DICONIX 150 1986\r\n'
       +b' WAS: Epson 96dpi\r\n'
       +b' NOW: PCL3 raster in ROM\r\n'
       +b' 300dpi -> 192x1152\r\n'
       +b' Driver: HP DJ500\r\n'
       +b' thernd2.com/diconix\r\n'
       +ESCB+b'x\x01'+b'\xff')
# ---- attribute balance + double-wide budget asserts ----
assert NSEG3.count(ESCB+b'E')==1 and NSEG3.count(ESCB+b'F')==1, 'bold unbalanced'
assert NSEG3.count(ESCB+b'W1')==1 and NSEG3.count(ESCB+b'W0')==1, 'double-wide unbalanced'
iW1=NSEG3.index(ESCB+b'W1'); iW0=NSEG3.index(ESCB+b'W0')
iE=NSEG3.index(ESCB+b'E'); iF=NSEG3.index(ESCB+b'F'); iCR=NSEG3.index(b'\r')
assert iE<iW1<iW0<iF<iCR, 'attributes must close before the CR'
DWRUN=NSEG3[iW1+3:iW0]
assert DWRUN==b'DiKon' and len(DWRUN)<=7, \
    'DW run must stay inside the stock-proven 7-glyph envelope (DICONIX)'
# title-line dot-cell budget (bytes from cell 0xC268): 17 spaces + prefix +
# DW run (x2) + bold tail, 32 B/char -- must clear 0xCCFF with margin
_ext=32*(17+11)+64*len(DWRUN)+32*len(b' M7V5i')
assert 0xC268+_ext+31<=0xCCFF, 'title line would leave the dot-cell buffer'
TP=S1+S2+NSEG3+S4+S5
TP_ORG=ORG+len(blob)                                 # first free byte after blob
TP_END=TP_ORG+len(TP)
assert TP_ORG==0x2F29, "text stream must start at 0x2F29 (pointer contract)"
# v5i HARD CEILING (supersedes v5g's 0x2FFF): the METAL-PROVEN extent is
# 0x2F29-0x2FF4 (= v5u, the burn that printed).  0x2FF5-0x3000 is f24B5
# glyph cell 240 -- virgin stock in every firmware that ever worked on
# metal; v5g wrote 6 bytes (0x2FF5-0x2FFA) into it.  Never exceed 0x2FF4.
assert len(TP)<=204, "stream exceeds the METAL-PROVEN window 0x2F29-0x2FF4 (%d B)"%len(TP)
assert TP_END<=0x2FF5, "stream must end <=0x2FF4 (0x2FF5+ = live f24B5 cell 240; end 0x%04X)"%TP_END
assert bytes(stock[TP_ORG:TP_END])==orig[TP_ORG:TP_END], "target window not virgin stock"
assert TP.count(b'\xff')==5 and TP.endswith(b'\xff'), "must be exactly 5 FF-terminated segments"
stock[TP_ORG:TP_END]=TP
# ---- repoint LXI DE,$0820 @0x075E (operand only; opcode asserted) ----
assert stock[0x075B:0x0761]==b'\x34\xF9\x07\x24\x20\x08', "0x075B not stock LXI HL,$07F9 / LXI DE,$0820"
stock[0x075F]=TP_ORG&0xff; stock[0x0760]=TP_ORG>>8
# script pointer LXI HL,$07F9 deliberately untouched (diagnostics unchanged)
# ---- v5i FONT-FORCE (self-test corruption + stray-text derail fix) --------
# The M7 blob + banner (0x2800-0x2FF4) occupy glyph cells of resident fonts
# 0x2D61 s21 (classes 0/4/5, cells '!'-'@') and 0x24B5 s12 (classes 3/6/7,
# cells 'g'+).  The self-test's six diagnostic rows render classes
# {0,1,2,3,4,6} (VV:77 modes 00/01/02/20/80/A0 via 0x0AE4), so four rows walk
# the dead cells on metal -- the exact corruption in Rob's 2026-08-18 v5g
# self-test photo ('!'-'@' garbage / 'A'+ clean; 'a'-'f' clean / 'g'+
# garbage) -- and stray host text in those classes can derail the renderer
# (the v5f crash class).  Stock already ships a quality lock: with VV:DF
# bit7 set, 0x0ACB-0x0AD2 forces every class to 1 (0x3C8E) except 2 (0x5AE8)
# -- both fonts fully intact.  v5i makes that force UNCONDITIONAL: NOP the
# JR at 0x0ACE.  Proven in the emulator class-loader unit test (clstest,
# 2026-08-18): stock DF7=0 loads bases {2D61,3C8E,5AE8,24B5,2D61,24B5} for
# the six modes; patched loads {3C8E x5, 5AE8} in both DF7 states ==
# byte-identical block loads to Kodak's own DF7=1 (DIP quality-lock) mode.
# ---- v5i FONT VARIETY (replaces v5h's unconditional force) ----------------
# v5h's 0x0ACE force fixed the corruption but made five of six self-test
# diagnostic rows identical (all class 1).  v5i reverts 0x0ACE to STOCK and
# instead rewrites the class->parameter-block pointer table at 0x0AFF so that
# EVERY class loads a block whose glyph base is one of the two intact fonts
# (0x3C8E s21 upright / 0x5AE8 s24 italic) -- same safety guarantee, delivered
# one level down -- while per-class METRICS differ (block fields -> VV:97
# buffer-bytes/char and VV:99 units/char, ratio 2.5 units/byte as stock):
#   class 0 CONDENSED 60u | 1 NORMAL 80u (stock 0x0B16) | 2 ITALIC (stock
#   0x0B1D) | 3 TIGHT 70u | 4 EXPANDED 100u | 5 NORMAL | 6 WIDE 120u | 7 NORMAL
# The four new 7-byte blocks live at 0x0820-0x083B inside the OLD self-test
# text block (0x0820-0x0880), dead since v5t relocated the text to 0x2F29:
# verified 2026-08-18 in the rig -- 0 reads, 0 executions across the full
# self-test; the dasm "CALF $0860/$087B" hits are font data misdisassembled
# as code (self-looping JRs around them prove it).
assert stock[0x0ACB:0x0AD7]==bytes.fromhex('45df80c4770269016382 4825'.replace(' ','')), \
    "0x0ACB class-force region not stock (v5i keeps it STOCK -- no NOP)"
_blocks = {
    0x0820: bytes.fromhex('8e3c15 18 02 3c 80'.replace(' ','')),  # CONDENSED 24B/60u
    0x0827: bytes.fromhex('8e3c15 1c 02 46 80'.replace(' ','')),  # TIGHT     28B/70u
    0x082E: bytes.fromhex('8e3c15 28 02 64 80'.replace(' ','')),  # EXPANDED  40B/100u
    0x0835: bytes.fromhex('8e3c15 30 02 78 80'.replace(' ','')),  # WIDE      48B/120u
}
for _a,_b in _blocks.items():
    assert bytes(stock[_a:_a+7])==orig[_a:_a+7], "block window 0x%04X not stock"%_a
    assert _b[0]|_b[1]<<8==0x3C8E and _b[2]==0x15, "block must use intact base 0x3C8E s21"
    assert _b[5]==_b[3]*5//2, "units must equal bytes*2.5 (stock pitch ratio)"
    stock[_a:_a+7]=_b
assert stock[0x0AFF:0x0B0F]==bytes.fromhex('0f0b160b1d0b240b0f0b0f0b240b240b'), \
    "0x0AFF class table not stock"
_tbl=[0x0820,0x0B16,0x0B1D,0x0827,0x082E,0x0B16,0x0835,0x0B16]
for _i,_p in enumerate(_tbl):
    stock[0x0AFF+_i*2]=_p&0xFF; stock[0x0B00+_i*2]=_p>>8
for _p in _tbl:                       # every entry: intact base, sane stride
    _blk=bytes(stock[_p:_p+7]); _base=_blk[0]|_blk[1]<<8
    assert _base in (0x3C8E,0x5AE8), "class table entry 0x%04X -> dead base 0x%04X"%(_p,_base)
    assert (_base,_blk[2]) in ((0x3C8E,0x15),(0x5AE8,0x18)), "base/stride mismatch"

assert bytes(stock[0x2FF5:0x8000])==orig[0x2FF5:0x8000], \
    "bytes >=0x2FF5 must be virgin stock (f24B5 cell 240 + live font space)"
# ---- v5f MUST be v5u outside the text region: code byte-identical ----
try:
    v5u=bytes(open('d150_m7v5u.bin','rb').read())
    assert bytes(stock[0x2800:0x2F29])==v5u[0x2800:0x2F29], "M7 blob differs from v5u"
    ALLOW=set(range(0x0820,0x083C))|set(range(0x0AFF,0x0B0F))|set(range(0x2F29,TP_END))
    pre=bytearray(stock[0x0000:0x2800])
    for _i in range(0x0820,0x083C): pre[_i]=v5u[_i]
    for _i in range(0x0AFF,0x0B0F): pre[_i]=v5u[_i]
    assert bytes(pre)==v5u[0x0000:0x2800], "pre-blob code differs from v5u beyond blocks/table"
    sb=bytes(stock)
    d=[i for i in range(0x8000) if sb[i]!=v5u[i]]
    assert all(i in ALLOW for i in d), \
        "diffs outside blocks/table/text: %s"%[hex(i) for i in d if i not in ALLOW][:8]
    print("v5i vs v5u: %d differing bytes = blocks 0x0820-0x083B + table 0x0AFF + text"%len(d))
except FileNotFoundError:
    print("WARNING: d150_m7v5u.bin not present; blob-identity cross-check skipped")
print("TESTPAGE: stream %d B @0x%04X-0x%04X (spare below 0x3000: %d B), LXI DE 0x075E -> 0x%04X"%(
      len(TP),TP_ORG,TP_END-1,0x3000-TP_END,TP_ORG))
open('d150_dikon_v5i.bin','wb').write(bytes(stock))            # 32K real image (27C256)
open('d150_dikon_v5i_32K.bin','wb').write(bytes(stock))        # explicit 32K alias
open('d150_dikon_v5i_64K_W27C512.bin','wb').write(bytes(stock)*2)  # 64K doubled (W27C512)
open('dikon_v5i_entry.txt','w').write("%d %d %d"%(Lb['M7STAR'],COLSA,COLSB))
json.dump(dict(list(Lb.items())+[('TESTPAGE',TP_ORG)]),open('dikon_v5i_labels.json','w'))
print("M7STAR=0x%04X DISPATCH=0x%04X DISCARD=0x%04X PROCESS_ROW=0x%04X SCANPASS=0x%04X PASSBYTES=0x%04X SWALLOW=0x%04X THR=0x%04X DTHR=0x%04X EMIT=0x%04X len=%d end=0x%04X WALKMAX=%d WALKMIN=%d THRESH=%d"%(
      Lb['M7STAR'],Lb['DISPATCH'],Lb['DISCARD'],Lb['PROCESS_ROW'],Lb['SCANPASS'],Lb['PASSBYTES'],Lb['SWALLOW'],Lb['THR'],Lb['DTHR'],Lb['EMIT'],len(blob),ORG+len(blob),WALK_MAX,WALK_MIN,THRESH))
