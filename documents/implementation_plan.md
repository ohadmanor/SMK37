# Implementation Plan: Unified Dry Synth Firmware for SMK-37 Elite

## Goal
Merge the synth engines and sound libraries from four repositories—[`Jr-106`](https://github.com/fabiolopesmusic/Jr-106), [`organvave`](https://github.com/ruppert/organvave), [`winampFM`](https://github.com/hericdk/winampFM), and [`smk37_open`](https://github.com/m-vave/smk37_open)—into a single **pure synth keyboard** firmware for the **M-Vave SMK-37 Elite** (`MODEL=elite`), designed around four core requirements:
1. **Instant sound switching** on a focused synth keyboard (no multi-track complexity).
2. **Maximum installed sound capacity** (300+ factory presets + expandable User Flash Bank + USB MIDI `.syx` import).
3. **Zero sequencer / looper / arpeggiator** (sequencer code removed; hardware buttons repurposed for bank/sound selection and editing).
4. **Zero audio effects** (pure dry engine output—no reverb, delay, chorus, rotary, or master FX—while preserving full on-device and browser-based sound editing & saving).

---

## Illustration & UI Mockup

![SMK-37 Elite Unified Dry Synth Mockup](file:///C:/Users/ohad.manor/.gemini/antigravity/brain/ec2ba15b-a75a-4789-81d0-00f6faa47339/mockup_ui_and_panel.png)

---

## 1. Architecture & Base Platform Decision

### Why Felucca/SLOOP (`Jr-106` / `organvave` `BOARD=smk37`) is the Base
| Repository | Architecture | SMK-37 Elite Support | What We Take From It | What We Drop |
|---|---|---|---|---|
| **`Jr-106`** | Felucca / SLOOP-lineage (`BOARD=smk37 MODEL=elite`) | Native (`SMK37.md`) | **Base firmware**, HAL, USB/OTA/recovery, `eng_juno.c` (Juno-106 VA DCO+VCF), `eng_fm6.c`, `eng_digital.c`, `eng_formant.c`, `editor/` | `seq.c`, `slicer.c`, `eng_slice.c`, `project.c`, `juno_chorus.c`, `fx.c`, `punch.c` |
| **`organvave`** | Felucca / SLOOP-lineage (`BOARD=smk37 MODEL=elite`) | Native (`SMK37.md`) | `eng_organ.c`, `eng_organ_xt.c`, `eng_organ_tables.h`, `eng_organ_presets.h` (91-tonewheel setBfree dry core) | `eng_rotary.c`, `eng_drive.c`, `eng_eq.c`, delay/reverb pools |
| **`winampFM`** | SLOOP 2.8.4-lineage | FM-1 (portable to `BOARD=smk37`) | Dry synth engines (`eng_analog.c`, `eng_noise.c`, `eng_phys.c`, `eng_trio.c`), playlist-style fast preset browser UI, web editor (`editor/`) | Tape/reel-to-reel sequencer, PARTY mode, 27 FX, visualizers |
| **`smk37_open`** | M-VAVE proprietary binary SDK (`sdk/`) | Native | **128-voice DX7 FM bank** (`factory_dx7.inc` / `factory_dx7_packed.inc`) + **DX7 `.syx` import/export** format (`fm_patch.h`, `fm_library.c`) | Proprietary `sdk/` libs, 8-track sequencer, 303/808/sampler, FX |

> [!IMPORTANT]
> **`smk37_open` License & SDK Note:** `smk37_open` links against M-VAVE's proprietary binary SDK and cannot be mixed directly with the open-source JieLi `pi32v2` linker layout used by `Jr-106` / `organvave`. Therefore, we build on the **open-source Felucca/SLOOP `BOARD=smk37` tree** and port `smk37_open`'s **DX7 patch data / SysEx parser** (compatible with `eng_fm6.c`) after verifying `smk37_open/LICENSE.md` compatibility with GPL-3.0.

```mermaid
flowchart LR
    subgraph Inputs["SMK-37 Elite Controls"]
        KEYS["37 Velocity Keys (C3-C6)"]
        PADS["16 RGB Pads (1-Tap Preset Recall)"]
        KNOBS["K1-K8 + Faders 1-4 (Direct Sound Edit)"]
        USB["USB MIDI (.syx Import / Web Editor)"]
    end

    subgraph Core["Single-Instrument Synth Core (No Seq, No FX)"]
        BROWSE["Unified Category List (Piano · Organ · Synth · Bass · Pad · Drums · SFX · User)"]
        ENG_FM["FM Engine (DX7 + winampFM patches)"]
        ENG_VA["VA Engine (Jr-106 patches)"]
        ENG_ORG["Organ Engine (Tonewheel patches)"]
        ENG_SYN["Analog / Phys / Noise / Drum Engines"]
        USER["User Flash Store (64+ slots)"]
    end

    subgraph Output["Dry Output Path"]
        MIX["Voice Mixer (No Delay / Reverb / Chorus)"]
        DAC["I2S Codec + USB Audio + TRS MIDI OUT"]
    end

    Inputs --> BROWSE
    BROWSE --> ENG_FM & ENG_VA & ENG_ORG & ENG_SYN & USER
    ENG_FM & ENG_VA & ENG_ORG & ENG_SYN & USER --> MIX --> DAC
```

---

## 2. Memory, Flash & Preset Capacity Budget

Removing the sequencer, looper, and all audio effects (`fx.c`, `juno_chorus.c`, `eng_rotary.c`, delay lines, reverb) reclaims substantial flash and SRAM (matching `organvave`'s slimming measurements where dropping delay + reverb freed **~166 KiB** of `.pool` SRAM and **~275 KiB** of flash):

| Resource | Hard Limit (SMK-37 Elite) | Estimated Usage (Dry 4-Engine) | Purpose |
|---|---|---|---|
| **App Flash Slot** | `0x97400` (**619,520 B**) | ~380–440 KB (code + tables) | Leaves **~180–240 KB** in flash for **320+ factory presets** (~128–256 B each) |
| **SRAM `.data + .bss`** | `98,304 B` (96 KiB) | ~45–65 KiB | Voice states + active patch + UI state |
| **SRAM `.pool`** | `344,064 B` (336 KiB, ≥ 8 KiB spare) | ~80–100 KiB (60 KB LCD canvas + 10 KB organ buses + scratch) | Over **230 KiB** free (no 131 KB delay / 35 KB reverb buffers) |
| **User Flash (`USRFLASH` / `VM`)** | `0x9D000..0xAFFFF` (76 KiB) + `0xC2000..0xEAFFF` | 64–128 User Preset slots | Stores user-edited & `.syx`-imported sounds persistently |

### Protected Flash Ranges (Never Touched)
- `0x00000–0x03FFF` (boot), `0xC0000–0xC1FFF` (BT pairing + factory `trimdat` calibration), `0xF4000–0xFDFFF` (stock resources), `0xFF000–0xFFFFF` (chip key/MAC).
- Preserve `OCTAVE- + OCTAVE+ (5s)` → UBOOT recovery and soft update key `F0 22 24 35 7D F7`.

---

## 3. Control & Sound-Editing Design (No Sequencer, No FX)

### Sound Switching (One Unified Deterministic GM Category List)
All sounds from the 4 engines are merged into **one unified, deterministic preset table** following **General MIDI (GM 001–129 + 130 USER)** order (see [sound_table_gm.md](file:///C:/Users/ohad.manor/.gemini/antigravity/brain/ec2ba15b-a75a-4789-81d0-00f6faa47339/sound_table_gm.md), never ordered by repo/engine origin):
- **GM Categories (15):** `PIANO` · `CHROMATIC` · `ORGAN` · `GUITAR` · `BASS` · `STRINGS` · `BRASS` · `REED/PIPE` · `SYN LEAD` · `SYN PAD` · `SYN FX` · `ETHNIC` · `PERC/DRUMS` · `SFX` · `USER`
- **Stability Rule:** Every build produces the exact same `#001..#445` order via `(gm_program, name_upper, source_priority, original_index)` with deterministic deduplication.
- **`K8` (Rightmost Encoder) & `<` / `>` Arrow Buttons:** Directly step to the **previous / next sound** in the unified list.
- **`K7` (Second Encoder from Right):** Directly switch **previous / next category** (`PIANO` → `CHROMATIC` → `ORGAN` → ... → `USER`).
- **`K1` (Leftmost Encoder):** Dedicated **Master Volume** control.
- **`K2`–`K6`:** Direct Sound Edit parameters (`KNOB BANK` flips parameter pages).
- **`KNOB BANK` Toggle — Dual Pad Mode:**
  1. **`KNOB BANK` = ON (lit) — Quick-Access Sound Selector:** Tapping any **Pad 1–16** instantly switches the Keyboard (`trk[0]`) to the favorite sound saved on that pad.
  2. **`KNOB BANK` = OFF (unlit) — Independent Pad Instrument (`trk[1]`):** Tapping the **16 Velocity Pads** plays the Pad Instrument simultaneously with the 37 Keys (`trk[0]`). **Default Pad Instrument: `#442 DEEP KIT`**.
- **`PAD BANK` (`KNOB BANK` + `FADER BANK` pressed together):**
  - **If `KNOB BANK` was ON:** Enters **Assign to Pad** → tap any **Pad 1–16** to save the current sound to that pad's quick-access slot.
  - **If `KNOB BANK` was OFF:** Immediately assigns the current sound to **all 16 Pads (`trk[1]`)** as the Pad Instrument (e.g., Drum Kit on pads + Piano on keys).
- **`PATCH` Button (Home / Return):** From any screen, editor, dialog, or menu, pressing `PATCH` **always returns immediately to the Main Play view** (cancelling any open edit/save overlay). When already on the Main Play view, tapping `PATCH` opens the Category Sound List browser (and tapping `PATCH` again returns to Main Play).
- **`SEQ` / `ARP` / `SEQ REC` / `FX` (Repurposed):** Quick-jump shortcuts directly to **Piano**, **Organ**, **Synth**, and **Drums** categories.

### Full 240×240 Display Layout (No Half-Screen Waste)
The Play screen uses the **entire 240×240 LCD height** (no empty bottom half), organized into clear full-width bands:
1. **Top Status Bar (0–32 px):** Prominent **Category Name** banner (color-coded by category) + `DRY` badge + Master Volume indicator (`K1`).
2. **Primary Sound Band (32–136 px):** Large **Sound Number (`#001`)** + **Category Label** + **Sound Name** in matching large **28 px (`&AF_L`)** typography, clearly legible at a glance.
3. **Live Control & Edit Strip (136–188 px):** Live parameter bars for `K2`–`K6` and `K7: CAT` / `K8: SOUND` navigation hints.
4. **Bottom Pad Grid Strip (188–240 px):** Visual 2×8 pad map showing the 16 instant-recall presets in the active category page, with the active sound highlighted.

### Sound Editing & Adding User Sounds (Dry)
- **`PARA` Button:** Toggle **Sound Editor** (pages `P1..P3` depending on active engine):
  - **DX7 / winampFM:** Algorithm, Feedback, Op1–Op4 Ratio/Level, Filter Cutoff/Reso, Amp ADSR.
  - **Jr-106 VA:** DCO Saw/Pulse/PWM, Sub Level, Noise, VCF Cutoff, Resonance, Env Depth, HPF.
  - **Organvave:** 9 Drawbars (via `Faders 1–4` + `FADER BANK`), Percussion 2nd/3rd/Fast/Soft, Key Click.
- **`K2`–`K6` + `KNOB BANK`:** Edit the visible parameters on the current editor page (`K1` stays Master Volume, `K7` switches Category, `K8` and `<` / `>` switch sounds or page inside the editor).
- **`Faders 1–4` + `FADER BANK`:** Bank A = Amp ADSR (`A / D / S / R`); Bank B/C = Organ Drawbars `1–4` / `5–8`.
- **`BT` (Save) Button:** Opens **Save User Sound** dialog → pick User Slot `U01–U64`, name via Pads/Encoders, commit to flash.
- **Browser Web Editor / Librarian (USB MIDI):** Adapt `winampFM/editor` + DX7 `.syx` SysEx loader so users can upload 32-voice DX7 `.syx` banks or edit/add custom patches from Chrome/Edge directly into User Flash.

---

## 4. Phased Implementation Plan

1. **Phase 1 — Fork, Rename & Slim Baseline (`Jr-106` `BOARD=smk37 MODEL=elite`):**
   - Fork `Jr-106` as the base repo; re-identify (`SMK-37 Elite_9xx`, unique `FELUCCA_DATA_FAMILY`, USB string containing `"SMK"`).
   - Strip `seq.c`, `slicer.c`, `eng_slice.c`, `project.c`, `fx.c`, `punch.c`, `juno_chorus.c`, and all delay/reverb buffers.
   - Verify green `MODEL=elite sh build.sh`, `fwsc_check.py`, and host tests.
2. **Phase 2 — Merge Dry Engines & Maximize Preset Banks:**
   - Port `organvave`'s dry tonewheel core (`eng_organ.c`, `eng_organ_xt.c`, `eng_organ_tables.h`, `eng_organ_presets.h` — without rotary/drive/EQ).
   - Port `winampFM`'s dry synth engines (`eng_analog.c`, `eng_noise.c`, `eng_phys.c`, `eng_trio.c`), drum/SFX engines (`eng_drum.c`, `KIT` & `SCRCH` vinyl scratch samples), and preset tables.
   - Port `smk37_open`'s 128-voice DX7 bank (`factory_dx7.inc`) onto `eng_fm6.c` and unify all 4 engines behind a single `synth_engine` dispatch interface.
3. **Phase 3 — Unified Sound Browser, Pad Recall & Dry Editor UI:**
   - Implement the 4 LCD screens shown in the mockup (`Play`, `Sound Browser`, `Dry Sound Editor`, `Save User Sound`).
   - Map `Pads 1–16`, `K1–K8`, `Faders 1–4`, and repurposed `SEQ`/`ARP`/`REC`/`FX`/`PATCH`/`PARA`/`BT` buttons.
   - Add host-rendered screen tests (PNG) and audio engine tests (WAV).
4. **Phase 4 — User Flash Store & USB MIDI `.syx` / Web Editor:**
   - Implement persistent 64-slot User Bank storage in `USRFLASH` / `VM` (`0x9D000..0xAFFFF`).
   - Add USB MIDI SysEx `.syx` single-voice & 32-voice DX7 import + Web Editor integration.
5. **Phase 5 — Hardware Verification on SMK-37 Elite:**
   - Owner performs full flash backup (`M-Flasher` + `verify_dump.py`), installs `MODEL=elite` `.fwsc`, tests all 4 engines, preset switching, editing, saving, and UBOOT recovery.

---

## Verification Plan
- **Automated (WSL2):** `MODEL=elite sh build.sh`, `sh scripts/build_all_models.sh --tests`, `fwsc_check.py --expect-model "SMK-37 Elite"`, host audio WAV renders + screen PNG golden checks, and memory budget assertions (`.ram_text` leaf-only, `hal/`-only MMIO, `.pool` spare ≥ 8 KiB).
- **Hardware (Owner):** Flash backup verified before first install; verify dry audio across all 4 engines, 1-tap pad preset switching, knob/fader sound editing, persistent User Bank save/load across power cycles, and `M-UPGRADE` / UBOOT recovery.
