# Controls and UX design for SMK-37 firmware

From fm1-to-smk37 `docs/04` + `docs/06` (patterns that ran on real units) and the originals (Makkuro37, Vector37,
Erik37, BB-37). Record every decision in the plan file (`assets/firmware-plan.yaml`) before coding it.

## 1. The panel at a glance

| Group | Count | IDs / notes |
|---|---|---|
| Keys | 37, velocity (two contacts, factory curves) | k = 0 (C3) .. 36 (C6); middle 27 = keys 5..31 (F3..G5) = the FM-1's keys; outer 10 = 0..4 (C3..E3) and 32..36 (G#5..C6) |
| Pads | 16, velocity + pressure, RGB (GRB WS2812) | hardware 0..7 = **top row**, 8..15 = bottom row, left to right; same index for hits and LEDs |
| Encoders | K1..K8 (endless) | `fm1_enc_take(0..7)`; one step per detent (`SMK_ENC_DIV 4`); K1 is often a virtual MASTER pot (24/1024 per detent) |
| Faders | 4 | 0..127 after median + IIR; use soft takeover |
| Wheels | pitch (springs to centre), mod | raw ~445..640 / ~474..629, mod up = lower raw; self-calibrate or teach |
| Buttons | 18 | 0 KNOB BANK · 1 FADER BANK · 2 `<` · 3 `>` · 4 OCTAVE- · 5 OCTAVE+ · 6 ARP · 7 NOTE REPEAT · 8 SCALE · 9 CHORD · 10 GLOBE · 11 BT · 12 PATCH · 13 PARA · 14 FX · 15 SEQ · 16 SEQ PLAY · 17 SEQ REC |
| Button LEDs | 19, on/off only (no dim/PWM) | LED i = button i; 18 = SEQ PLAY's red half |
| Screen | 240 x 240 colour IPS | ~77 ms for a full frame at 12 MHz SPI: redraw only what changed |
| Pedal jack | 1 (analog, mux C addr 6) | no plug detect; sustain / start-stop are common choices |
| TRS jack | MIDI **OUT** only | UART1 TX PC7; there is no MIDI IN on the SMK |
| USB-C | device only (no VBUS out) | USB-MIDI (+ optional CDC console, UAC audio) |

FM-1 equivalents (printed meaning, used by ports and handy for dual-board firmware): PATCH = HOME, CHORD = ENV,
NOTE REPEAT = LFO, SCALE = SEL, PARA = EDIT, GLOBE = GLO, BT = SAVE, SEQ PLAY = PLAY, SEQ REC = REC, OCTAVE-/+ =
OCT-/+, FX = FX, SEQ = SEQ, ARP = ARP. Extras with no FM-1 twin: KNOB BANK, FADER BANK, `<`, `>`. Knobs in the
FM-1 workflow: K1 MASTER, K2 SELECT, K3 ALGORITHM, K4 PRESETS, K5..K8 = KNOB 1..4 (fm1-base's `plat.h` instead
maps K1..K4 = KNOB 1..4, **K5 = MASTER**, K6..K8 = SELECT/ALGO/PRESET — check your skeleton).

Reserved combos — keep them working so recovery stays possible:
- **OCTAVE- + OCTAVE+ held 5 s** (when idle) → UBOOT / update mode (Felucca family, all originals).
- OCTAVE- held at power-on → USB rescue/recovery updater; OCTAVE- + OCTAVE+ at power-on → hardware calibration.
- If m-bootloader is installed: **SEQ REC / SEQ PLAY held at power-on** belong to it — don't use them.

## 2. Two base rules

1. **No doubles.** A control never repeats another control's job unless the owner asks. Before giving a control a
   job, list what has no direct control yet.
2. **Firmware's own layout first** — for ports (the FM-1 manual must still apply). A new firmware can drop this rule
   and design for the SMK panel directly.

## 3. Pattern chooser

| Control | Pattern | Seen in | Choose when |
|---|---|---|---|
| Pads | **Steps in reading order** (1-8 top, 9-16 bottom), track colours, playhead bright, off dark | SLOOP, X0X, OberVave, Felucca PR | a 16-step sequencer |
| Pads | **Voices + one big gesture** (gate voices; a CHAOS pad) | Makkuro37 | drone / multi-voice / performance instrument |
| Pads | **Strum plate** (top row low strings, bottom high; keybed holds the chord) | FoMni | chord instrument, arpeggiator |
| Pads | **Sound picker** (turn the sound knob → one category on the pads; tap = pick + preview; `<` `>` page; KNOB BANK pins) | SLOOP | many presets |
| Pads | **Function keys** (modifiers moved off the keybed so all 37 keys play) | ChoralRoot | firmware with modifier keys |
| Pads | **Memories** (tap load, hold 1 s save; USER slots) | Vector37, Erik37 | preset-centric instruments |
| Pads | **Drum kit** (group colours: kick red, snare white, hats cyan, perc violet) | SLOOP Multichannel | finger drumming |
| Pads | **Arranger / launch** (bar-quantised cues, parts change on the next bar) | BB-37 "Band", Polly | groovebox, arrangement |
| Faders | **Banks with soft takeover** (FADER BANK cycles A level / B filter / C reverb / D delay; LED lit off bank A) | SLOOP, Makkuro37, FoMni, OberVave | per-track settings or > 4 jobs |
| Faders | **What has no direct control** (standing effect amounts, sends, balances) | MAKU | knobs already reach every on-screen parameter |
| Wheels | **Bend + vibrato** (±2..±7 st; 5.5-10 Hz, up to ±½..1 st) or one macro | all | almost always; slew the bend ~6 ms (wheel has ~100 steps per side) |
| Wheels | BEND RANGE setting (±1,2,3,4,5,7,12) | Snoop37 | there's a settings menu |
| Wheels | Teach ends in the hardware calibration, store a small object | Snoop37 `OBJ_WCAL` | full range on every unit |
| Keys | KEY VELOCITY setting: DYNAMIC (default) / SOFT / HARD / FIXED 64/100/127, applied in one helper for keys and pads | Snoop37 | there's a settings menu |
| Outer keys | Extend the range; or drums on a drum track (C3 kick, D3 snare, E3 hat; G#5 cowbell, A5 open hat, B5 crash, C6 ride; a black key plays its left white neighbour); or chord types (FoMni) | SLOOP, FoMni | |
| Knobs | **FM-1 top row** (K1 MASTER, K2-K4 the firmware's own encoder order, K5-K8 on-screen dials in colour) | SLOOP, X0X, FoMni | FM-1 workflow |
| Knobs | **A page per button, eight columns** (a button opens its page, K1-K8 set its 8 columns, `<` `>` turn pages) | Makkuro37 | many parameters per voice |
| Knobs | **Layers** (a button tap opens a K1..K8 set) | Vector37 | |
| TRS | MIDI OUT mirrors USB MIDI out (hook the one function that queues USB-MIDI packets, before the "USB configured" check; ring of whole messages; one byte per 10 kHz tick; 3 ms timeout; quiet after 4) + a TRS MIDI OUT ON/OFF or channel setting | Snoop37, Vector37, BB-37 | the firmware sends MIDI |
| DAW mode | Controller map (SLOOP: K1-K8 CC 70-77, faders CC 20-23, pads notes 36-51 ch 10, transport CC 110-119, mod CC 1; toggle `<`+`>`), stored map, rate-limit 1 per 8 ms | SLOOP Multichannel, PP37 | controller use |
| Whole firmware | **A toy for children**: volume cap (clamp the virtual pot too), fixed velocity in one switch, no menu reachable by accident, grown-up controls hidden on purpose | Rainbow mode | kids / safe-by-default |

Pad implementation notes: convert pad numbering in one place; a pad press must end the note it started even if the
layout changed meanwhile (store the note per pad); with `SMK_PAD_EVENTS 1` pads arrive as events
(`smk_pad_take()` → `pad<<8 | vel`, vel 0 = release) instead of note bits; light pads from UI state once per frame,
flush between LCD transfers; offer **PAD LIGHT** 25/50/75/100 % (full drive is very bright; Vector37 caps at ~39 %
with a knee so dim states stay visible). An outer-key drum hit lights no pad (pads show steps).

## 4. Screen and UX rules (the owner's rules from the ports; keep unless told otherwise)

1. **Group by meaning.** Lay screens out by function; the knob block at the bottom, in panel order (eight knobs in
   one row).
2. **Touch, then see.** The screen shows what you touch first: the value next to the thing, a short hint line.
3. **Same colour, same place.** A colour means the same thing on screen, pads and knob caps (the hub's knob caps:
   K1-K4 grey, K5-K8 blue/green/yellow/orange track colours).
4. **No hidden modes.** Every state is visible (LED, header, colour). A held button only lends something while held.
5. **Play first.** Sound at power-on, few menus, nothing that needs the manual to make a noise.

Rendering: no full framebuffer; draw into a strip canvas in `.pool` and DMA it (`cv_begin/cv_blit`); dirty tiles
(Vector37: 8x8 tiles with per-tile hashes) or a few horizontal strips (noterush37); service input while the LCD DMA
runs so chords aren't staggered. Fonts: Terminus BDF via `tools/gen_font.py` (1x/2x/3x) or anti-aliased Inter
Tight/DotGothic16 via raqm (Felucca 1.8, Speak37). Keep product names and patch names free of trademarks and artist
names ("inspired by" belongs in docs only).

## 5. Settings menu conventions seen

Hold PATCH (or BT) for SETUP. Common SMK-only items: PAD LIGHT, KEY VELOCITY, BEND RANGE, TRS MIDI OUT (OFF/ch),
MIDI IN channel, KNOB LAYOUT, SUSTAIN PEDAL, USB AUDIO / USB SERIAL, HARDWARE CALIBRATION, START SOUND, ABOUT
(credits, licences, sample attributions). Store new settings in spare bytes/bits with 0 = the old default, or in a
small versioned object of their own, so older data still loads.
