# SMK-37 hardware map (datasheet for firmware work)

Distilled from genkigenki/fm1-to-smk37 `docs/01-hardware.md` (CC BY-NC 4.0, snapshot 2026-11). When the kit and
this file disagree, the kit wins: `git clone https://github.com/genkigenki/fm1-to-smk37`.

Status tags: **V** = verified on a real SMK-37 Pro with custom firmware; **A** = analysis of stock v016, not yet
confirmed on hardware.

## Contents
1. Models · 2. SoC/boot · 3. Flash map · 4. Calibration record · 5. Display · 6. RGB pad LEDs ·
7. Key matrix (keys, buttons, encoders, button LEDs) · 8. Analog (pads, faders, wheels, pedal, battery) ·
9. Power · 10. Audio · 11. MIDI · 12. USB · 13. What differs from the FM-1

## 1. Models

SMK-37 Pro, **SMK-37 Elite**, MKE-P37 and Donner Starrykey 37 Play share this hardware and run the same firmware
code. Only the model name (identity) differs, so build one package per model. Starrykey 37 Play uses the Pro
package (its name is too long for a package identity). No hardware difference between Pro and Elite is documented
anywhere in the community sources; everything below was measured on a Pro and applies to the Elite.

## 2. SoC, boot, memory

| Item | SMK-37 | Status |
|---|---|---|
| SoC | JieLi AC791N (WL82 family), pi32v2 core | A |
| Flash | 1 MiB SPI NOR. JEDEC **0xEB6014** on the kit's tested Pro; **0x856014 (Puya) on an SLOOP-tested Elite**; newer FM-1s ship 0xB36014 (UC25HQ80). Allow-list all three (`FL_JEDEC_OK` / `hal/fm1_flash_id.h`); read the id during the backup | V |
| SPL + boot config (0x0000-0x3FFF) | byte-identical to the FM-1 | A |
| Chip key | 0x980F (same as FM-1) | A |
| App execution | XIP at **0x02000120**; app.bin starts at flash 0x4120 | V |
| Update loader `ota.bin` | byte-identical to the FM-1's | A |
| RAM budget seen in ports | ~98,304 B usable by the app (Felucca: 93-94 KB used) | V |

Firmware that allow-lists the JEDEC id (Felucca, SLOOP) must accept every part above. With an unknown part it runs
without saving and the loader refuses to write (safe, but "settings don't save" — the first thing to check on a new
batch). The flash driver only uses generic NOR commands (9F, 05/35, 06, 20, 02, 0B).

App slot: the SLOOP-lineage packer links the SMK app with an XIP length of **0x97400 (619,520 B)** (stock app is
0x974B8); ChoralRoot/BB-37 keep the FM-1's 0x8DFBC (they have a boot stub at a fixed FM-1 offset). Either fits the
SMK's PRCT 0x9D000; use the slot your skeleton's `fm1pkg_make.py` defines.

## 3. Flash map (1 MiB)

Stock region table (v016, analysis). Region entries for VM, BTIF, USRTRIM, USRFLASH, USR are **absolute** offsets
(some unpackers wrongly add 0x4000).

| Range | Stock SMK-37 v016 | Custom-firmware use (reference layer) | Rule |
|---|---|---|---|
| `0x00000-0x03FFF` | header, SPL, boot config | — | **never write** |
| `0x04000-0x9CFFF` | app area (PRCT): head 0x4000, app.bin 0x4120 | app; only the update loader writes; XIP slot `0x97400` | loader only |
| `0x9D000-0xBAFFF` | VM key-value store (stock spans 0x9D000-0xBFFFF) | the firmware's own store; owner tag at **0xAF000**; extras `0xB1000-0xBAFFF` | ok |
| `0xBB000-0xBFFFF` | (VM) | update staging: custom loader + update record at 0xBFF00 | loader/OTA only |
| `0xC0000-0xC0FFF` | BTIF: Bluetooth pairing | — | **never write** |
| `0xC1000-0xC1FFF` | USRTRIM: factory key/pad/wheel calibration | read only | **never write** |
| `0xC2000-0xEAFFF` | USRFLASH (stock user data / presets) | samples or large objects `0xC2000-0xE9FFF` (2 x 80 KiB in the layer) | ok (overwrites stock user data) |
| `0xEB000-0xF3FFF` | not in region table | — | leave alone |
| `0xF4000-0xFDFFF` | USR: stock resources (needed for return to stock) | — | **do not write** |
| `0xFE000-0xFEFFF` | not listed | (SLOOP's FM-1 settings live here on the FM-1 — must move on the SMK) | leave alone |
| `0xFF000-0xFFFFF` | key_mac: chip key + MAC | — | **never write** |

Region flags in the stock table: VM `12 81`, PRCT `92 82`, BTIF `92 82`, USRTRIM `92 81`, USRFLASH `92 81`,
USR `92 81`. An SMK package must carry the SMK region table: PRCT size `0x9D000`, VM `0x9D000`/`0x23000`,
BTIF `0xC0000`, USRTRIM `0xC1000`, USRFLASH `0xC2000`/`0x29000`, USR `0xF4000`/`0xA000`.

The update loader may only write `0x04000-0x9CFFF` and `0x9D000-0xBFFFF`.

## 4. Calibration record (USRTRIM, 0xC1000) — read, never write

| Offset | Size | Contents | Stock default |
|---|---|---|---|
| +0x000 | 8 | header | |
| +0x008 | 16 x 5 x u16 | pad curves, 5 rising points each | 50, 550, 720, 850, 950 |
| +0x0A8 | 37 x 5 x u16 | key velocity curves | 5, 640, 800, 920, 980 |
| +0x21A | 5 x u16 | extra curve (pedal) | 20, 850, 920, 980, 1010 |
| +0x224 | 8 | marker `trimdat\0` (flash **0xC1224**) | |

Stock accepts the record only if the marker matches and every curve rises strictly; otherwise it **writes defaults
over it** and the unit's factory tuning is gone forever. Firmware must read + validate the same way and fall back to
defaults *in RAM only*. Boot self-test: 8 bytes at 0xC1224 == `trimdat\0`.

## 5. Display

| Item | SMK-37 | FM-1 | Status |
|---|---|---|---|
| Controller | ST7789V IPS, 240 x 240, no window offset | ST7789 240x240 with a row offset | V |
| Bus | SPI1 **group A** (`IOMAP_CON1` bit 4 = 0): CLK **PB6**, MOSI **PB7** | group B: PC9/PC10 | V |
| CS / DC | CS **PC8** (active low), D/C **PB5** (low = command) | CS PC7, D/C PC8 | V |
| Reset / backlight | no reset pin; no backlight control (always on) | backlight PA2 | V |
| SPI1 regs | `0x11D00` CON, +4 BAUD, +8 BUF, +0xC DMA addr, +0x10 DMA count; CON `0x4021`, BAUD 4 (~12 MHz) | same | V |
| Pixels | RGB565 high byte first, MADCTL 0x00, COLMOD 0x05, INVON | | V |

Init sequence: wait 100 ms → `11` SLPOUT, wait 120 ms → `36`=`00` → `3A`=`05` → `B2`=`0C 0C 00 33 33` →
`B7`=`35` → `BB`=`32` → `C2`=`01` → `C3`=`15` → `C4`=`20` → `C6`=`0F` → `D0`=`A4 A1` →
`E0`=`D0 08 0E 09 09 05 31 33 48 17 14 15 31 34` → `E1`=same 14 bytes → `21` INVON → clear 240x240 black → `29`.
(Some SMK-first firmwares run the LCD at ~20 MHz; keep 12 MHz unless measured.)

## 6. RGB pad LEDs

- 16 WS2812-class LEDs, one data line on **PC10** = SPI1 MOSI in **group B** (`IOMAP_CON1` bit 4 = 1). PC9 (group
  B clock) stays an analog input (it is ADC ch8).
- Encoding: one SPI byte per LED bit, MSB first: `0xF0` = 1, `0xC0` = 0. SPI1 BAUD 8 (~6.67 MHz, 1.2 µs/bit).
- Frame: reset zeros + 16 x 24 bytes. Stock sends 36 zero bytes; **send ~250 zero bytes** (newer WS2812 parts need a
  longer reset, otherwise a pad lights its neighbour). Colour order **GRB**.
- Chain slot per hardware pad: pad 0→0, 1→15, 2→14, 3→13, 4→12, 5→11, 6→10, 7→9, 8→1, 9→2, 10→3, 11→4, 12→5, 13→6,
  14→7, 15→8.
- LEDs and LCD share SPI1 on different pin groups. Flush: wait for LCD DMA done and CS (PC8) high → set bit 4 + BAUD
  8 → DMA the frame → wait → clear bit 4, restore LCD baud. Never switch groups during a DMA. Flush from the main
  loop (once per UI frame when changed). Keep PC10 a low output between frames.

## 7. Key matrix

### 7.1 Scan hardware

| Signal | SMK-37 | Status |
|---|---|---|
| Column drivers | 4 x 74HC595 (32 bits) via **SPI2 group C**: CLK PA3, MOSI PA4 (`IOMAP_CON1` bits 17..16 = `10`) | V |
| Latch / OE | PA1 pulse high after each shift / PA0 held low | V / A |
| Return rows 0..7 | **PA2, PA5, PA6, PA7, PA9, PH6, PH8, PH9** inputs, pull-ups, low = closed | V |
| SPI2 regs | `0x11E00` CON, +4 BAUD, +0xC DMA addr, +0x10 count; CON `0x4020`, BAUD 5, then enable bit 0 | V |

595 word (4 bytes by DMA, little-endian in memory): bits 31..24 column 0..7 select (active low, one-hot);
23..16 column 8..15; 15..0 button-LED lines (active low) **except bits 5..3 = analog mux address**.
Column word: `~(0x01000000 << c)` for c < 8, `~(0x00010000 << (c-8))` for c ≥ 8.

16 columns x 8 rows: rows 0..4 keybed, 5..6 buttons, 7 encoders. Codes below are `col << 4 | row` in hex.
**Scan order per step:** read rows (they belong to the column latched one step earlier) → pulse latch for the word
shifted last step → start DMA of the next column's word. Reference: one step per 10 kHz tick → frame = 1.6 ms
(**625 frames/s**; the FM-1 scans 909/s — count time in ms, never frames).

### 7.2 Keybed: 37 keys, two contacts (k=0 is C3, k=36 is C6)

| k | c1 | c2 | k | c1 | c2 | k | c1 | c2 | k | c1 | c2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 10 | 52 | 10 | c0 | 62 | 20 | 61 | 83 | 30 | 64 | 24 |
| 1 | 20 | 72 | 11 | d0 | 42 | 21 | 71 | 93 | 31 | 74 | 34 |
| 2 | 30 | 92 | 12 | e0 | 22 | 22 | 81 | a3 | 32 | 84 | 44 |
| 3 | 40 | b2 | 13 | f0 | 12 | 23 | 91 | b3 | 33 | 94 | 54 |
| 4 | 50 | d2 | 14 | b0 | 32 | 24 | a1 | c3 | 34 | a4 | d4 |
| 5 | 60 | f2 | 15 | 11 | 33 | 25 | b1 | d3 | 35 | b4 | f4 |
| 6 | 70 | e2 | 16 | 21 | 43 | 26 | c1 | e3 | 36 | c4 | e4 |
| 7 | 80 | c2 | 17 | 31 | 53 | 27 | d1 | 23 | | | |
| 8 | 90 | a2 | 18 | 41 | 63 | 28 | e1 | 13 | | | |
| 9 | a0 | 82 | 19 | 51 | 73 | 29 | f1 | 14 | | | |

Keys 5..31 (F3..G5) = the FM-1's 27 keys. Outer keys: 0..4 (C3..E3) and 32..36 (G#5..C6).

**Velocity (stock algorithm, reused by ports):** contact 1 closes → note time. Contact 2 closes (debounced) →
`T = 10 + elapsed in 0.1 ms` (same scan → 10). `x = 1023 - T` (1 if T > 1022). Look x up in the key's 5-point curve
t[0..4]: x ≤ t0 → 1; x > t4 → 1023; else segment i with t[i-1] < x ≤ t[i]:
`v = (i-1)*256 + (x - t[i-1])*256/(t[i]-t[i-1])`. MIDI velocity `max(1, v >> 3)`. Note-off when contact 1 opens
(stable a few scans); releasing only contact 2 keeps the note. ~4 ms stroke = full velocity, >~100 ms = minimum.
If hard playing all reads max, scan key rows more often.

### 7.3 Buttons: 18 (rows 5-6) — verified names

| id | code | name | id | code | name | id | code | name |
|---|---|---|---|---|---|---|---|---|
| 0 | 26 | KNOB BANK | 6 | 75 | ARP | 12 | 95 | PATCH |
| 1 | 76 | FADER BANK | 7 | 65 | NOTE REPEAT | 13 | 55 | PARA |
| 2 | 96 | < | 8 | 25 | SCALE | 14 | 85 | FX |
| 3 | 56 | > | 9 | 45 | CHORD | 15 | 35 | SEQ |
| 4 | 66 | OCTAVE- | 10 | 15 | GLOBE | 16 | 16 | SEQ PLAY |
| 5 | 36 | OCTAVE+ | 11 | 86 | BT | 17 | 46 | SEQ REC |

Debounce 2-4 frames. `FM1_NBTN` = 18 on the SMK (14 on the FM-1).

### 7.4 Encoders K1..K8 (row 7) — verified order

K1 97/a7 · K2 37/47 · K3 17/27 · K4 b7/c7 · K5 57/67 · K6 77/87 · K7 d7/e7 · K8 f7/07 (A/B).
Decoder: state `A | B<<1`, accept after stable 2 frames, keep a 6-bit history of 3 states, count only when the last
two transitions agree: one direction histories `0x07, 0x1E, 0x21, 0x38`, other `0x0B, 0x12, 0x2D, 0x34`. 4 counts
per cycle; **one detent = one cycle → divide by 4** (stock divides by 2 = two steps per click). Flip sign if
reversed.

### 7.5 Button LEDs: 19 single-colour, two commons

| LED | button | grp,bit | LED | button | grp,bit |
|---|---|---|---|---|---|
| 0 | KNOB BANK | 0,12 | 10 | GLOBE | 0,11 |
| 1 | FADER BANK | 1,2 | 11 | BT | 0,10 |
| 2 | < | 0,0 | 12 | PATCH | 1,1 |
| 3 | > | 1,0 | 13 | PARA | 1,9 |
| 4 | OCTAVE- | 0,13 | 14 | FX | 1,8 |
| 5 | OCTAVE+ | 1,13 | 15 | SEQ | 1,10 |
| 6 | ARP | 0,2 | 16 | SEQ PLAY | 1,12 |
| 7 | NOTE REPEAT | 0,1 | 17 | SEQ REC | 1,14 |
| 8 | SCALE | 0,9 | 18 | (spare; SEQ PLAY's red half) | 1,11 |
| 9 | CHORD | 0,8 | | | |

LED lines = low 16 bits of the 595 word, active low. Commons are the second USB PHY's pads as GPIO: register
`0x16A0C`, bit 17 = group 0, bit 18 = group 1, low = on; keep GPIO-mode bits set (`| 0x1000F`). Alternate groups
per scan frame, switch at column 0. Take LED indices from the reference layer.

## 8. Analog inputs

ADC: **ch1 = PA8 (mux A), ch8 = PC9 (mux B), ch2 = PA10 (mux C)**; pins analog (no buffer, no pulls). Regs
`0x13100` CON, `0x13104` result (10-bit). **SMK timing: CON = `0x400D | ch << 8`, set bit 4 (enable), then bit 6
(start); done = bit 7; ~40 µs.** The FM-1 timing (`0xF04E`/`0xF06E`, ~200 µs) misses every conversion at a 100 µs
tick (classic bring-up bug). Clear bit 14 of `0x11900` before each conversion. Three 8:1 muxes share the address in
595 bits 5..3 (takes effect one step later). Reference: 8 addresses x 3 channels = 24 steps (2.4 ms).

| Addr | Mux A (ch1) | Mux B (ch8) | Mux C (ch2) |
|---|---|---|---|
| 0 | pad 1 | pad 9 | fader idx 1 |
| 1 | pad 2 | pad 10 | fader idx 2 |
| 2 | pad 3 | pad 11 | fader idx 3 |
| 3 | pad 0 | pad 8 | fader idx 0 |
| 4 | pad 4 | pad 12 | pitch wheel |
| 5 | pad 7 | pad 15 | mod wheel |
| 6 | pad 5 | pad 13 | pedal jack |
| 7 | pad 6 | pad 14 | battery |

**Pads (verified 2026-10-10 with `padtest`):** top row = hardware pads 0..7 (mux A), bottom row = 8..15 (mux B),
left to right. Same index for ADC and LED. Older notes/comments saying the opposite are wrong. Convert to reading
order in one place (`SMK_PAD_OF_WHITE` / `SMK_WHITE_OF_PAD`). Baseline: start 100, -1 when reading below, +2 while
below curve point 0. Hit at baseline+24; peak of next 3 samples through the pad's 5-point curve → velocity;
release below baseline+12 for 2 samples. Pressure: raw ≤ 512 → `raw>>4`, else `min(127, (raw-512)/4 + 32)`.

**Faders:** mux C 0..3, index 0..3 = FADER 1..4, full scale 1023. Median-of-3 → slow **signed** IIR (unsigned
wraps on downward moves) → 0..127 with ±1 dead band that still reaches both ends. Soft takeover in the UI.

**Wheels:** pitch (addr 4) rest ~535, travel ~445..640; mod (addr 5) ~474..629, **up = lower raw**. Travel varies
per unit: self-calibrate (centre at power-on, follow slow drift at rest in *time*, widen range to extremes seen,
dead band ~12). Better: teach ends in a hardware calibration and store a small object (Snoop37 `OBJ_WCAL`).

**Pedal:** addr 6, ~985 with nothing plugged; stock inverts and maps through the extra curve; no plug-detect (A).
**Battery:** addr 7; stock thresholds raw 530/560/602 (4 levels) (A).

## 9. Power

Hard slide switch, no soft latch (A). **PB1** = charger status input (low = charging) and the 8 s reset pin.
**Never drive PB1, never enable its pull-down**; don't copy the FM-1's ADC init that uses PB1 for battery.
Low battery in stock = quiet state (scan stopped, pads blank), not power-off.

## 10. Audio

DAC, output stage and sample-rate setup identical to the FM-1; Felucca's audio driver and engines run unchanged (V).

## 11. MIDI

| Item | SMK-37 | FM-1 |
|---|---|---|
| TRS jack | **MIDI OUT** (UART1 TX on **PC7**) | MIDI IN on PH8 |
| USB MIDI | class-compliant (V) | same |

**PH8 is a matrix row: TRS MIDI IN does not exist on the SMK** (no TRS clock in). Keep `FELUCCA_UART` 0 and its
`#error`. MIDI OUT setup (A, Snoop37 2.6.4 driver): `IOMAP_CON3` bit 7 clear, bits [23:20] = 1; PC7 PU=1, PD=1,
output low, DIE=1; UART1 (`0x12100`) `CON0` = 0x3400, BAUD 383 (31250 from 48 MHz), UTEN, no RX. Send: set
`CON0` bit 13, write `BUF` `0x1210C`; bit 15 (TPND) = sent. Never block: one byte per 10 kHz tick with a timeout.
Jack listed as type A (unmeasured) — tell users to try a type-B adapter if a synth doesn't respond.

## 12. USB

| Item | SMK-37 Pro | FM-1 |
|---|---|---|
| Stock VID:PID (A) | 4353:B64B | 4C4A:C755 |
| Stock strings | "SMK-37 Pro Midi", "SMK-37 Pro Audio" | "FM-1 Midi" |
| Update loader | 4D4A:4155, name from the update record | same |
| Mask-ROM bootloader | `WL82 UBOOT1.00`, 4C4A:8057, USB mass storage (V) | same |

Felucca-family firmware brings its own descriptors (VID/PID, audio, MIDI, CDC serial) and they work unchanged (V).
Host tools must accept port names containing `SMK` (substring, case-insensitive; Windows shows `MIDIIN2 (name)`).
**The SMK gives no VBUS on USB-C**: USB-host experiments need a powered hub.

## 13. FM-1 → SMK differences at a glance

| Area | FM-1 | SMK-37 |
|---|---|---|
| Input | 2x595 bit-banged, 11x6 matrix, 27 keys (no velocity), 14 buttons, 7 encoders + MASTER pot | SPI2 DMA, 16x8 matrix, 37 velocity keys, 18 buttons, 8 encoders (K1 = virtual MASTER), 16 RGB pads, 4 faders, 2 wheels, pedal |
| LEDs | 27 key LEDs + 14 button LEDs (column bitmaps) | 16 RGB pads (SPI1 group B) + 19 button LEDs |
| Display | SPI1 group B, CS PC7, D/C PC8, backlight PA2 | SPI1 group A, CS PC8, D/C PB5, no backlight pin |
| Flash | JEDEC 0x856014, FM-1 map | JEDEC 0xEB6014, SMK map with protected ranges |
| MIDI | TRS IN (PH8) | TRS OUT (PC7) |
| Frames | 909/s | 625/s |
| Audio, USB, engines | — | unchanged |
