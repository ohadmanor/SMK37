# DrySynth37 — Unified Dry Synth Architecture & Lessons Learned

This reference captures the concrete implementation patterns, memory optimizations, and hardware bug fixes discovered while building **DrySynth37** (a unified, dry, sequencer-free synth keyboard firmware for the **M-Vave SMK-37 Elite** merging `Jr-106`, `organvave`, `winampFM`, and `smk37_open` DX7 voices).

## 1. Base Architecture & Build Command
- **Working repo (WSL2):** `/home/ohadmanor/src/smk37-synth` (branch `dry-synth`), forked from `fabiolopesmusic/Jr-106` (`BOARD=smk37`, Felucca/SLOOP-lineage) with `Felucca-Engines` submodule.
- **Build command (WSL2):**
  ```sh
  source ~/.bashrc && source ~/.venv-fw/bin/activate
  cd ~/src/smk37-synth && FELUCCA_JUNO=1 BOARD=smk37 MODEL=elite sh build.sh
  ```
- **Verify package:**
  ```sh
  python3 -I scripts/fwsc_check.py build/drysynth-smk37-elite.fwsc --expect-model "SMK-37 Elite"
  ```
- **FPU flags:** `tools/build.py` adds `"-mfprev1", "-ffp-contract=off"` to `CFLAGS` (required by `eng_organ.c` single-precision float DSP).
- **Windows DevOps script (`devops/build_fwsc.bat`):** Every time a new feature, generator, asset, sound table, or build flag is added, **update `devops/build_fwsc.bat`** so the one-click Windows build script stays in sync and reproduces the full build + `fwsc_check.py` verification cleanly.
- **Identity & Storage:** Package stem `drysynth-smk37`, identity `SMK-37 Elite_900`, USB product `DrySynth SMK37`, `storage.c` data family `DRYSYN` (`SMK37DATADRYSYN`).

## 2. Merging the 4 Repositories (Zero Sequencer, Zero FX)
- **Zero FX (`FELUCCA_DRY=1` in `core.h` & `fx.c`):**
  - Replace `.pool` FX buffers (`dly_buf`, `cho_buf`, `rev_comb`, `rev_u`) with tiny dummy arrays and bypass `fx_buses`, `juno_chorus`, `track_dist`, `track_insert`, `slicer_track`, and `perf_master`. Frees **~204 KB** of `.pool` SRAM.
  - Zero sequencer in `seq.c`: `events_block()` drains live keys, wheels, pedal, dual-pad notes, and USB MIDI, then returns before `seq_tick` / `arp_step` / `chain_tick` / `click_tick`.
- **Organvave (`eng_organ.c`, `eng_organ_xt.c`, `eng_organ_tables.h`, `eng_organ_presets.h`):**
  - Placed in engine slot 7 (`ENGI_ORGAN = 7u`, replacing `ENG_WHEEL`) so `NENGINES` stays `<= 14` (preserving `favorites.c` / `midi_learn.c` static asserts).
  - **Critical `.bss` fix:** Declare `static org_t org __attribute__((section(".pool")));` (`org_init()` already calls `memset(&org, 0, sizeof org)`). This moves ~15 KB out of `.bss` into `.pool`.
  - **Critical preset fix:** `apply_preset_to()` does NOT populate `org_patch[]`. When loading an Organ preset, always call `org_set_patch(ORG_FACTORY[sub % ORG_NFACTORY])` so drawbars and percussion actually sound.
- **DX7 128-Voice Bank (`tools/gen_dx7_bank.py` -> `build/gen/dx7_bank.h`):**
  - Parsed from 128-byte packed DX7 voices (`factory_dx7.inc`, 16 KB total) and loaded into `ENG_FM6` via `fm6_load_raw128()`.
  - **Critical `fm6_poll()` fix:** `fm6_load_raw128()` MUST set `trk[ti].p[P_E7] = (int16_t)FM6_OWN`, `fm6_slot[ti] = (uint8_t)FM6_OWN`, and clear `fm6_own_ok` bit—otherwise `fm6_poll()` immediately overwrites every DX7 voice with `FM6_FACTORY[0]`!
- **Samples (`tools/gen_samples.py`):**
  - Replaced unused `"alias"` slot 1 with `("SCRCH", "kit")` from `winampFM` (`assets/samples-cc0/SCRCH`) for vinyl scratch SFX (+16 KB ADPCM).

## 3. Deterministic General MIDI Sound Table (`tools/gen_gm_table.py`)
- Generates `build/gen/gm_sounds.h` (`GM_TABLE[]`, `GM_CAT_NAMES[15]`) deterministically at build time.
- **Stability rule:** Map every sound to GM program `001..129` (plus `130 USER`), deduplicate by normalized name using fixed source priority (`SAMPLE` → `Organvave` → `Jr-106` → `DX7` → `Felucca/winampFM`), and sort by `(gm_prog, name_upper, src_prio, original_index)`. Guarantees identical `#001..#389` ordering on every build.

## 4. Hardware Controls, Sustain Pedal, Mod Wheel & Dual Pads
- **Encoders & Buttons (`unified_synth.c`):**
  - `K1` (`SMK_ENC_MASTER`): Master Volume
  - `K2..K6`: Direct Sound Edit (`KNOB BANK` flips Tone vs Env/Glide in Editor)
  - `K7` (`EN_K3`, 2nd from right): Change GM Category
  - `K8` (`EN_K4`, rightmost) & `<` / `>`: Change Sound
  - `PATCH`: Always returns immediately to Main Play view from any screen/menu/overlay (toggles Category Browser only when already on Main Play)
  - `PARA`: Dry Sound Editor · `BT`: Save User Sound
- **Dual-Mode Pads (`KNOB BANK` + `PAD BANK`):**
  - `KNOB BANK` OFF (default): Pads play independent Pad Instrument (`trk[1]`, default `DEEP KIT`) via `smk_pad_dual` in `smk_input.h` + `seq.c` `events_block()`, simultaneously with the 37 keys (`trk[0]`).
  - `KNOB BANK` ON (lit): Pads act as 1-tap Quick-Access Favorite Sound shortcuts (`uni_fav[16]`).
  - `PAD BANK` (`KNOB BANK` + `FADER BANK` pressed simultaneously, detected in `ui_input.c`):
    - If `KNOB BANK` ON → opens Pad Assign screen; tap Pad 1–16 to save current sound to that pad.
    - If `KNOB BANK` OFF → assigns current sound to all 16 pads (`trk[1]`).
- **Physical Sustain Pedal (`fm1_in.pedal`):**
  - Poll `uni_pedal_poll()` inside `seq.c` `events_block()` (audio ISR, NOT main loop) so `uni_sustain` / `uni_sustain_up()` is atomic with `trk_note_on` / `trk_note_off`. Auto-detects normally-open (`raw > 700`) vs normally-closed (`raw < 300`) at boot.
- **Universal Mod Wheel (`t->mw` in `voice.c`):**
  - Routes `t->mw` to vibrato + filter cutoff modulation on all non-drum synth engines, and to scanner vibrato (`org.vibm`) on Organvave.

## 5. Display & Font Gotchas (240×240 LCD)
- **Canvas height limit (`gfx.c` `CV_MAX`):** `cv_begin(240, h, ...)` silently clamps `h` to `CV_MAX / 240 = 124 px`! **Always split full 240×240 screens into 3 bands** (e.g. `36 px` at `y=0`, `110 px` at `y=36`, `94 px` at `y=146`), each `<= 124 px`, or the bottom of the screen will be clipped black.
- **Large 28 px Sound Names (`&AF_L`):** Upstream `tools/gen_aa_font.py` only generates 41 glyphs for `AF_L`. Change `("L", v + "@600", 28, (32, 126), EXTRAS, 0.0, PHASES_L)` so full ASCII sound names render in 28 px (`cv_text_in`).
