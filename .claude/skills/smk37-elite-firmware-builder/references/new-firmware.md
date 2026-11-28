# Writing a new firmware for the SMK-37 (Elite)

How the existing originals are built (Makkuro37, Vector37, Speak37, Erik37, BB-37, noterush37) and how to make a new
one. Snapshot 2026-11; the repos evolve, so read the chosen skeleton's own README/BUILDING/DESIGN docs after cloning.

## Contents
1. Pick a skeleton · 2. The workflow · 3. Rename / identity checklist · 4. Runtime model · 5. Input, LEDs, MIDI API
· 6. Screen · 7. Audio engine and CPU · 8. Storage · 9. Console and bring-up · 10. Tests and simulator ·
11. Docs, release, licences · 12. Also on the FM-1? · 13. Elite notes

## 1. Pick a skeleton

| Skeleton | Repo to start from | Licence consequence | Pick it when |
|---|---|---|---|
| **A. SLOOP-layer single unit** (recommended default) | **github.com/genkigenki/Vector37** (most complete: pad events, pad RGB + PAD LIGHT, TRS MIDI out, faders, wheels, golden screens, fps model, web sim, optional FM-1 build). Makkuro37 for a simpler table-driven UI | GPL-3.0 (derivatives stay GPL-3.0) | an SMK-first synth / instrument / game; fastest path (noterush37 did exactly this) |
| **B. fm1-base + felucca-bsp app** | github.com/charlesvestal/fm1-base (copy `template/`; erik37 and smk37-repair are built this way; `git clone --recursive`) on github.com/hugelton/felucca-bsp | MPL-2.0 platform: your app files may use any licence | a clean `plat.h` contract, licence freedom, SMK + FM-1 + host sim + web emu from one `./build.sh`. Check pad velocity / TRS out support in `plat.h` first |
| **C. Full Felucca / SLOOP tree + own unit** | Speak37 pattern: github.com/hugelton/Felucca (needs a board layer: genkigenki/Felucca `smk37`, on 1.6) or genkigenki/sloop-fm1 `smk37` | GPL-3.0-only | you want Felucca's sequencer, engines, editor, installer site |
| **D. Port an existing FM-1 firmware** | the firmware + github.com/genkigenki/fm1-to-smk37 | upstream's | the idea already exists on the FM-1 → follow the kit's `AGENTS.md` (outside this skill's main focus) |

Note: Felucca `main` (1.8.x) has **no SMK target** (PR hugelton/Felucca#237 is unmerged, built on 1.6; Felucca now
splits `firmware/bsp` (MPL-2.0) and `firmware/engines` (MIT) into submodules and says other devices are out of
scope). Don't expect `BOARD=smk37` on upstream Felucca.

## 2. The workflow (owner decides and does hardware; you code)

0. **Interview and plan.** Ask a few questions at a time and fill `assets/firmware-plan.yaml` (copy it into the new
   repo as `firmware-plan.yaml`): concept and sound, what plays on the keys / pads / faders / wheels / knobs /
   buttons (offer the patterns in `controls-and-ux.md`), screen style and colours, presets and what is stored,
   extras (TRS MIDI out, USB audio, DAW mode, pedal), name, licence, identity number, data family, USB name, which
   models. Show the file and get an OK. Change the file first, then the code.
1. **Environment.** `sh scripts/setup_wsl_toolchain.sh --check` inside WSL; fix what's missing (`toolchain-and-build.md`).
2. **Fork and baseline.** The owner forks the skeleton on GitHub (or you start a new repo from it with its licence
   and credits). Clone with `-c core.autocrlf=false` under `~/src`, build it **unchanged** for the Elite
   (`MODEL=elite sh build.sh`), run `sh tests/run_tests.sh`. A green baseline proves the toolchain before any change.
   Work on a branch; the owner merges and pushes.
3. **Rename** (section 3) → build → `fwsc_check.py --expect-model "SMK-37 Elite"` shows your identity.
4. **Build the feature in small, host-tested steps:** engine first (render to WAV in the host test, listen),
   then screens (host-rendered PNG, look at them), then controls, storage, settings. Keep the main-loop order,
   the update path and the recovery combos untouched.
5. **Build all models** (`sh scripts/build_all_models.sh --tests` inside WSL) and keep budgets green.
6. **Device loop.** Before the very first install the owner makes and verifies a full flash backup
   (`install-and-recovery.md` §2). Hand over package path + SHA-256 + identity + what changed; the owner installs,
   plays, reports (or pastes the console). Fix, rebuild, repeat. Log what was tested on which unit in the plan's
   `device_tests` (say exactly what was tested and nothing more).
7. **Docs and release** (section 11).

## 3. Rename / identity checklist (skeleton A; noterush37 is a worked example)

- [ ] Unity file `firmware/src/<name>.c` (renamed) and the `-c` source + package stem in `tools/build.py`.
- [ ] `MK_VERSION`, `BRAND_NAME`, `BRAND_CRASH`, `BRAND_RESCUE` in the unity-file prologue; splash/boot screen.
- [ ] `FELUCCA_DATA_FAMILY "XXXXXXX"` — **unique, 1..7 chars `[A-Z0-9]`** (owner tag `SMK37DATA` + family at 0xAF000).
- [ ] USB strings (`usb.c` `STR2[]`, UTF-16): product and "<Name> Update" — **include "SMK"** (or another word from
      the installers' `PORT_RE`) so installers probe the port; e.g. "NoteRush SMK37".
- [ ] Identity number (`BOARD_PREFIX`/`PRODUCT` in build.py): pick a family not used by others (see
      `packages-and-identity.md` §2), ≤ 20 chars with "SMK-37 Elite_", no 0x7D-marker collision. Keep the loader
      identity `ota-<model>_7xx` or `_9xx` so the common installers can resume an interrupted install.
- [ ] `tests/panel.h` / screen test brand and includes; docs, README, site strings; `LICENSE` and SPDX headers;
      copyright lines (keep the upstream authors, add yours).
- [ ] Remove the parent's presets/assets you don't use (space) and its name from the UI.

## 4. Runtime model (skeleton A, same in the Felucca family)

- **Unity build:** one translation unit includes every `.c` in order ("order matters"). HAL is header-only in
  `firmware/hal/`; **all register access lives there** (enforced by `mmio_check`).
- **TIMER5 ISR at 10 kHz** (priority 4, above audio's 3): `fm1_input_tick()` (one matrix column per tick → 1.6 ms
  frame, 625 frames/s), ms counter (TIMER4, 24 MHz), `smo_tick()` (TRS byte), `usb_poll` at 2 kHz (no USB IRQ).
- **Audio ISR (ALNK0, I2S to the codec):** nominal FS 44100 (true 44118 Hz = 24 MHz/544), half buffer
  `HALF_FRAMES 256` (5.8 ms) rendered in `CTL = 32`-sample control blocks (726 µs), Q15 → `<< 7` to 24-bit stereo.
  The ISR measures `cpu_q8` and peak.
- **Main loop (~60/s):** `fm1_wdt_feed` → `usb_retry` → bootguard clear after 30 s healthy → OCT- + OCT+ 5 s → UBOOT
  → `ota_service` / `usb.ota_req` → `ota_session` / `usb.uboot_req` → `cdc_task` → `midi_poll` → `ui_input` →
  `ui_leds` → `padled_flush` → `draw_frame`, then spin on input until ~15 ms elapsed.
- **Boot:** WDT armed; bootguard (2 failed boots in 30 s → recovery updater, 3rd → ROM UBOOT); `.data`/`.ram_text`
  copy; guards; OCT- held at power-on → `recovery_main` (USB updater, no synth); `lcd_init`, splash,
  `fm1_input_init`, `smk_trim_load(0xC1000)` (read-only factory curves), UI, audio, USB, TIMER5.
- **ISR ↔ main:** volatile rings with `RING_PUBLISH()` barriers; the UI pushes events (`ev_push(EV_ON/EV_OFF…)`) or
  sets volatile gates; never block in an ISR; no waits for UART/LCD inside audio.
- Optional **second core** (`cpu1.c`, `FELUCCA_CPU1/CPU2`; X0X/Melodee start-up): SLOOP Multichannel and Mewcoder
  split DSP across cores; most originals are single-core.

## 5. Input, LEDs, MIDI API (`firmware/hal/smk_input.h`, volatile `fm1_in`)

| Need | API |
|---|---|
| Keys | `fm1_in.keys` (u64, bit k = key k, 0 = C3); `fm1_in.key_vel[37]` 1..127 (factory curves); FM-1 view `notes` (27 bits F3..G5) |
| Outer keys in FM-1 mode | `smk_extkey_take()` → `key<<8 | vel` (vel 0 = release), -1 empty |
| Buttons | `fm1_in.buttons` bits 0..17; `pressed = fm1_input_edges(&released)`; `FM1_OCT_BOTH` |
| Encoders | `fm1_enc_take(e)` signed detents, e = 0..7 for K1..K8 |
| Virtual MASTER | `fm1_adc_read(FM1_ADC_MASTER)` 0..1023 on K1 (24 per detent) — or use K1 freely |
| Pads | `#define SMK_PAD_EVENTS 1` → `smk_pad_take()` → `pad<<8 | vel`; `fm1_in.pad_press[16]` pressure 0..127; helpers `SMK_PAD_OF_WHITE`, `SMK_WHITE_NOTE`, `smk_pad_piano`, `smk_pad_grid` |
| Faders / wheels / pedal / battery | `fm1_in.fader[4]` 0..127; `fm1_in.wheel[2]`, `pedal`, `batt` raw 0..1023 |
| Pad RGB | `padled_set(pad, r, g, b)` (marks dirty) + `padled_flush()` in the main loop between LCD transfers (~0.8 ms) |
| Button LEDs | `fm1_led_key(id, on)` (on/off only) |
| TRS MIDI OUT | `smo_put(usb_midi_pkt)`, `smo_on(on)`; `usb.c midi_out_event()` mirrors USB out to TRS |
| USB MIDI | in: `midi_in_q` ring via `midi_poll`; out: `midi_out_q` (safe from the audio ISR) |
| fm1-base (skeleton B) | `plat_keybed`, `plat_keybed_vel(k)`, `plat_pad_hits`, `plat_pads_held`, `plat_fader(i)` (-1 settling), `plat_wheels(&p,&m)`, `plat_pad_rgb`, `plat_pad_lights`, `plat_buttons`, `plat_enc(EN_*)`, `plat_midi_in/send`, `plat_ms`, `plat_cpu_pct`; app implements `app_init`, `app_render(lr, n, master_q12)`, `app_frame`, `app_say` |

Hardware details behind these (pins, matrix codes, ADC muxes, LED chain) are in `hardware.md`.

## 6. Screen

240x240 ST7789 RGB565 (byte-swapped), no framebuffer. Draw into a strip canvas `cv_px` in `.pool` and DMA it:
`cv_begin(w,h,bg)`, `cv_pset`, `cv_rect`, `cv_line`, `cv_text(x,y,font,s,c)`, `text_w`, `draw_text_box(...)`,
`cv_blit(x,y)` → `lcd_blit` (non-blocking; `lcd_sync` waits), `lcd_fill`, `RGB(r,g,b)`, `palette_set`. A full screen
costs ~77 ms at 12 MHz (115 KB): redraw only what changed (Vector37 dirty 8x8 tiles with hashes; noterush37 5
strips). LCD clock: keep 12 MHz (`LCD_BAUD 4`) unless tested on a unit (Speak37 runs 20 MHz). Smaller canvas
(`240*48`) and smaller big font save tens of KB. Generate screenshots for docs from the host renderer.

## 7. Audio engine and CPU

- Fixed point throughout (Q15/Q12/Q30, TPT SVF, tanh LUT); no `double`, no 64-bit division; single-precision FPU
  only if deliberately enabled (`-mcpu=r3 -mfprev1 -ffp-contract=off`, as X0X/BB-37) and checked that no soft-double
  routines link.
- Budget: the half buffer is 5.8 ms; stay well under it. Clock ~320 MHz typical (units seen 240-360). Vector37:
  ~380 instructions/sample per typical voice, 8 voices ≈ 53 % typical / 80 % worst. Add a **CPU guard**: shed voices
  above ~85 % of a half, give them back after ~2 s under ~55 %. Count sheds/underruns and show them on the console.
- Hot loops into `.ram_text` / `.ram_hot` (leaf code only, no calls; BB-37 places the 808/303 renders in RAM).
- Master chain pattern: DC blocker → peak limiter → soft clip; FX (chorus, delay, Dattorro plate) in `.pool`.
- Samples: ADPCM in flash, read in place from XIP (Erik37: 392 KB bank, 4.25 bits/sample block ADPCM; BB-37 IMA
  ADPCM). Big data that doesn't fit the app slot can go to USRFLASH `0xC2000-0xE9FFF` — then release the stock marker
  first (section 8).
- Engine lists stored by index in presets/projects are **append-only**.

## 8. Storage

- Objects are A/B pairs of 4 KiB sectors from 0x9D000 (`st_sector(obj, copy) = 0x9D000 + (obj*2 + copy)*0x1000`),
  32-byte header (magic `FELU`, seq, CRC32) written last, payload at +256 (≤ **3840 B**), highest valid seq wins.
- Skeleton A expects **exactly 9 objects** so the owner tag lands at **0xAF000** (a `_Static_assert` enforces it):
  reuse spare objects (noterush37) or remap like Speak37. Extras go to `0xB1000-0xBAFFF`; avoid 0xB0000.
- Records carry magic, version and parameter counts so later builds read older data; new settings use spare bytes
  with 0 = old default. Save ~3 s after the last change with no key held (an erase silences audio briefly).
- The first boot clears another firmware's data (owner tag) — say so in the README.
- **Never** write `0x0-0x3FFF`, `0xC0000-0xC1FFF`, `0xF4000-0xFDFFF`, `0xFF000+`. Keep the allow-list, its
  `_Static_assert`s and the RAM-driver guard (`FL_GUARD`) from the board layer; never widen them to make something fit.
- Using USRFLASH (`0xC2000-0xE9FFF`): erase the stock marker sector **0xEA000 before the first write**
  (`st_stock_release()` / fm1-base does it), or a return to stock gives "every key reads C"; document that a return
  to stock then needs the hub's Repair to keep calibration. If you overwrite stock areas on purpose (BB-37's Elite
  percussion bank), back up those areas host-side first and provide the restore.

## 9. Console and bring-up

Build with the CDC console (`FELUCCA_CDC=1`, or the skeleton's flag; `FELUCCA_CDC_ON=1` = on from boot). The owner
enables USB SERIAL in the firmware's menu (SLOOP SMK: HOME → USB → USB SERIAL), restarts, opens the serial port (any
baud). Commands seen: `help`, `status`, `cpu`, `voices`, `in` / `smk` (raw pads, faders, wheels, buttons, encoders,
`adc_ok`/`adc_miss`), `padtest` (hardware pads 8..11 light R, G, B, W — the first four of the **bottom** row),
`leds`, `bled N`, `flr OFF [LEN]`, `memr`, `note N VEL`, `preset N`, `dbg`, `crash`, `uboot yes`. No console?
OberVave shows a panel-check screen while KNOB BANK is held.

Bring-up checks: ADC runs (`adc_miss` ~0), pads idle at baseline and the top row is 0..7, faders reach 0 and 127,
pitch wheel rests ~535 and mod moves the other way, one encoder step per detent in K1..K8 order, all 37 keys C3..C6
with velocity, a save survives a power cycle, and flash 0xC1224 still reads `trimdat` (via `flr` where the console
allows that window, or in the next backup).

## 10. Tests and simulator

Keep every module host-testable: engine → WAV + level/clip/DC checks; screens → PNG + golden hashes; board tests
(flash allow-list on every erase/program address, owner tag, storage, OTA with `-DT_MODEL=1` Elite / `=2` MKE,
loader range); static CPU budget from the disassembly; an fps model if the screen is busy. Web simulator
(`web/sim`, emcc, AudioWorklet drives the device clock; exports `sim_render`, `sim_fb`, `sim_pads`, `sim_key`,
`sim_pad`, `sim_enc`, `sim_fader`, `sim_wheel`, `sim_midi`): the owner can try UI changes before flashing, and
the hub can host it. Headless `node web/sim/sim_test.mjs` in CI.

## 11. Docs, release, licences

- README: what it is and how it plays (controls table per model-agnostic panel names), install (web installer link
  and `tools/fm1_install.py`), **the way back** (M-UPGRADE with the model's own V016), rescue (OCT- at power-on,
  OCT- + OCT+ 5 s), "installing clears another firmware's stored data", "Unofficial firmware, not affiliated with
  or endorsed by M-Vave. At your own risk", what was tested on which model, credits and licences. Template:
  `assets/README-template.md`.
- Release: `--release X.Y` per model → `<name>-X.Y.fwsc`, `<name>-elite-X.Y.fwsc`, `<name>-mke-X.Y.fwsc` +
  SHA256SUMS (+ optional FM-1 build); GitHub release on the owner's repo; optional build attestation; publish the
  exact released files (rebuilds differ by `__DATE__`). Listing on the hub: open an issue/discussion at
  github.com/genkigenki/fm1-to-smk37 or ask in r/MVaveFirmware.
- GPL-3.0 builds must offer complete corresponding source (incl. submodules and generators). Never ship stock
  firmware, dumps, disassembly or SDK files in the repo (the three SDK tool files go only into the package,
  Apache-2.0). Felucca's icon/panel assets are not GPL (all rights reserved, §7 permission). Sample packs keep their
  CC terms (Salamander CC BY 3.0 → attribution on ABOUT and README). No trademarks in product, patch or release names.

## 12. Also on the FM-1?

Write features against capabilities, not boards (`CAP_PADS`, `CAP_FADERS`, … zero on the FM-1 with fallbacks in the
same place), keep each board's panel code in its own file (Vox37: `vo_panel_smk.c` / `vo_panel_fm1.c`), count time
in ms not frames (625 vs 909 frames/s), FM-1 storage addresses inside the FM-1 windows, identity `FM-1_9XY`, 20-block
FM-1 package, installers refuse cross-board packages. Details: fm1-to-smk37 `docs/07-develop-for-both.md` and
`docs/10-smk37-to-fm1.md`.

## 13. Elite notes

- The Elite is the same hardware as the Pro: `MODEL=elite` only changes identity strings and the package stem.
  Build and test on the Elite first (the owner's unit), ship Pro and MKE packages too.
- Elite units have been seen with flash JEDEC 0x856014 (Puya) — make sure the flash allow-list includes it, or saves
  silently go RAM-only.
- The update record name on the Elite is `ota-SMK-37 Elite_016` (20 bytes) — the board layer handles it; don't
  hard-code the Pro name anywhere.
- Installs through m-bootloader's MIDI mode leave an Elite reporting as a Pro; reinstall the Elite package.
