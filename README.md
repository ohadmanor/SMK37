# DrySynth37 (v1.0.1) — Unified Dry Synth Keyboard Firmware for M-Vave SMK-37 Elite

**DrySynth37 v1.0.1** turns the **M-Vave SMK-37 Elite** into a dedicated, pure **dry synth keyboard** with **420 curated, deduplicated factory sounds + 32 User Flash slots**, organized in a **deterministic General MIDI (GM) category order** (displays `DrySynth37 v1.0.1` on the startup splash screen).

It merges the synth engines and sound libraries from four open-source repositories—[`Jr-106`](https://github.com/fabiolopesmusic/Jr-106), [`organvave`](https://github.com/ruppert/organvave), [`winampFM`](https://github.com/hericdk/winampFM), and [`smk37_open`](https://github.com/m-vave/smk37_open)—while stripping out all sequencer/looper features and all audio effects (no delay, reverb, chorus, or master FX) for pure dry sound, maximum preset capacity, and instant live playability.

---

## Key Features

- **420 Unique Curated Factory Sounds + 32 User Slots:** One unified list sorted deterministically in **General MIDI (GM 001–129 + 130 USER)** order across 15 musical categories (`PIANO`, `CHROMATIC`, `ORGAN`, `GUITAR`, `BASS`, `STRINGS`, `BRASS`, `REED/PIPE`, `SYN LEAD`, `SYN PAD`, `SYN FX`, `ETHNIC`, `PERC/DRUMS`, `SFX`, `USER`).
- **Zero Sequencer & Zero Effects:** Pure dry audio straight from the synth engines (`FELUCCA_DRY=1`).
- **Dual-Mode 16 RGB Pads (`KNOB BANK` + `PAD BANK`):**
  - **`KNOB BANK` OFF (Default):** Play a separate **Pad Instrument** on the 16 velocity pads (default: **`DEEP KIT`**) simultaneously while playing any sound (default: **`PIANO`**) on the 37 velocity keys!
  - **`KNOB BANK` ON (Lit):** Use the 16 RGB pads as **1-tap Quick-Access Favorite Sound** shortcuts.
- **Full On-Device Sound Editing & Saving:** Edit active sound parameters with `K2`–`K6` and `Faders 1–4`, then store custom patches to User Flash (`BT`).
- **Physical Sustain Pedal & Universal Mod Wheel:** Auto-polarity sustain pedal support (normally open & normally closed) across all engines + universal Mod Wheel vibrato/filter modulation.
- **Safe Recovery Preserved:** Keeps `SMK-37 Elite` model identity (`M-UPGRADE` compatible) and `OCTAVE- + OCTAVE+ (5s)` UBOOT recovery.

---

## Screen Mockups (240×240 LCD)

![DrySynth37 5-Screen Overview](documents/screens_overview.png)

> Interactive HTML mockup: open [`documents/screen_mockup.html`](documents/screen_mockup.html) in any browser to simulate button presses and inspect every screen.

---

## How to Operate the Keyboard

### 1. Encoders (`K1` – `K8`)
| Control | Function |
|---|---|
| **`K1`** (Leftmost) | **Master Volume** (live `VOL %` shown in top status bar) |
| **`K2` – `K6`** | **Direct Sound Edit** parameters (`KNOB BANK` flips Tone vs Env/Glide when in Editor) |
| **`K7`** (2nd from right) | **Change Category** (`PIANO` → `CHROMATIC` → `ORGAN` → ... → `USER`) |
| **`K8`** (Rightmost) | **Change Sound** (Previous / Next sound `#001`–`#452`) |

### 2. Navigation & Function Buttons
| Button | Function |
|---|---|
| **`<` / `>` Arrows** | **Previous / Next Sound** (or flip Editor page when in Dry Sound Editor) |
| **`PATCH`** | **Always returns immediately to Main Play view** from any screen, editor, dialog, or menu. When already on Main Play, tapping `PATCH` toggles the **Category Browser**. |
| **`PARA`** | Toggle **Dry Sound Editor** (`K2`–`K6` edit active parameters; `KNOB BANK` flips Tone vs Env/Glide) |
| **`BT`** | Open **Save User Sound** dialog → tap **Pad 1–16** to save your edited sound into User Flash (`U01`–`U32`) |
| **`SEQ`** | Quick-jump to **`PIANO`** category |
| **`ARP`** | Quick-jump to **`ORGAN`** category |
| **`SEQ REC`** | Quick-jump to **`SYN LEAD`** category |
| **`FX`** | Quick-jump to **`PERC/DRUMS`** category |
| **`OCTAVE-` / `OCTAVE+`** | Shift keyboard octave down / up (hold **both for 5 s** to enter UBOOT recovery) |

### 3. Dual-Mode 16 RGB Pads (`KNOB BANK` & `PAD BANK`)
- **`KNOB BANK` OFF (unlit — Default):**
  - The 16 velocity pads play the **Pad Instrument** (`trk[1]`, default **`DEEP KIT`**) while the 37 keys play the active keyboard sound (`trk[0]`, default **`PIANO`**).
  - **Assign a new sound to ALL 16 Pads:** Browse to any sound (e.g., `DRUM KIT`, `SCRCH`, or `BASS`), press **`PAD BANK`** (**`KNOB BANK` + `FADER BANK` pressed simultaneously**) → that sound is immediately assigned to all 16 pads!
- **`KNOB BANK` ON (lit):**
  - Tapping any **Pad 1–16** instantly switches the keyboard to the favorite sound stored on that pad.
  - **Assign a sound to a specific Pad:** Browse to any sound, press **`PAD BANK`** (**`KNOB BANK` + `FADER BANK` simultaneously**), then tap **Pad 1–16** to save it to that pad.

### 4. Faders, Wheels & Pedal
- **`Faders 1–4`:** Amp Envelope (`Attack`, `Decay`, `Sustain`, `Release`) with smooth parameter pick-up.
- **`Pitch Wheel`:** Pitch bend on the active keyboard sound.
- **`Mod Wheel`:** Universal vibrato + filter modulation across all synth engines (and scanner vibrato `VIB 1–3` on Organ).
- **`Sustain Pedal`:** Plug in before powering on (auto-detects normally-open and normally-closed polarity).

---

## How to Install & Recovery

> [!IMPORTANT]
> **First-time safety checklist:**
> 1. Ensure your SMK-37 Elite is on stock **V016** first (if on V013/V015, update with M-Vave's **M-UPGRADE** first).
> 2. Take a **full flash backup** before your first custom install using **M-Flasher** (`backup`) or `jl-uboot-tool`, and verify two dumps with:
>    ```sh
>    python -I smk37_skill/scripts/verify_dump.py dump1.bin dump2.bin
>    ```
>    *(Factory key/pad/wheel calibration at `0xC1224` is unique to your unit and cannot be re-downloaded.)*
> 3. Always verify the package matches your model (**never** flash an FM-1 or Pro package onto an Elite):
>    ```sh
>    python -I smk37_skill/scripts/fwsc_check.py devops/dist/drysynth-smk37-elite.fwsc --expect-model "SMK-37 Elite"
>    ```

### Installing `drysynth-smk37-elite.fwsc`
1. Connect your **SMK-37 Elite** to your PC via USB-C and power it on.
2. **Option A — Web Installer (Chrome or Edge):**
   - *(Windows tip: enable `chrome://flags/#use-winrt-midi-api` first to prevent the browser from hanging at "switching to update mode".)*
   - Open the SMK-37 Web Installer at `https://genkigenki.github.io/smk37/`, click **Connect**, drop/select `devops/dist/drysynth-smk37-elite.fwsc`, and click **Install**.
   - If Chrome/Edge gets stuck at *"switching to update mode"*, close all Chrome/Edge processes in Task Manager, reopen, click **Connect**, and click **Install** again.
3. **Option B — M-Flasher or CLI (`fm1_install.py`):**
   - Flash `devops/dist/drysynth-smk37-elite.fwsc` using [M-Flasher](https://github.com/jvitkauskas/m-flasher) or `python tools/fm1_install.py devops/dist/drysynth-smk37-elite.fwsc` (requires `pip install mido python-rtmidi`).

### Recovery & Returning to Stock Firmware
- **Enter Update / UBOOT Mode manually:** Hold **`OCTAVE-` + `OCTAVE+` for 5 seconds** (or hold **`OCTAVE-`** while powering on for recovery updater mode).
- **Return to M-Vave Stock Firmware:** Because DrySynth37 preserves the `SMK-37 Elite` model identity and protected stock flash regions, simply run **M-UPGRADE** with M-Vave's official `SMK-37 Elite_016.fwsc` (or flash it via M-Flasher).

---

## Building from Source (Windows + WSL2)

Run the included DevOps build script to compile, verify (`fwsc_check.py`), and copy `drysynth-smk37-elite.fwsc` + `SHA256SUMS` into `devops\dist\`:

```bat
devops\build_fwsc.bat
```

---

## Project Structure

- `devops/` — [`build_fwsc.bat`](devops/build_fwsc.bat) automated WSL2 build & verification script.
- `documents/` — [Implementation Plan](documents/implementation_plan.md), [Interactive HTML Screen Mockup](documents/screen_mockup.html), [5-Screen Overview](documents/screens_overview.png), [GM Sound Table](documents/sound_table_gm.md), and [Firmware Plan](documents/firmware-plan.yaml).
- `smk37_skill/` — Model-agnostic agent skill ([`SKILL.md`](smk37_skill/SKILL.md)), toolchain/verification scripts, and [DrySynth37 Architecture Reference](smk37_skill/references/drysynth37-architecture.md).
- `devops/dist/` *(gitignored)* — Built `.fwsc` firmware packages and `SHA256SUMS`.

---

## Credits & Licences

Built on the open-source SMK-37 community ecosystem (GPL-3.0-only):
- **Felucca / Felucca-Engines:** Leo Kuroshita / Hügelton Instruments
- **Jr-106:** Fabio Lopes Music (FLM Firmware Lab)
- **Organvave / setBfree:** Guilherme Ruppert & setBfree authors
- **winampFM:** hericdk
- **SMK37 OPEN (DX7 bank):** M-VAVE (`smk37_open`)
- **SMK-37 Board Layer & Tools:** genkigenki (`fm1-to-smk37`)

---

## Complete Sound List (Deterministic General MIDI Order)

| # | GM | Category | Sound Name | Source | Engine |
|---|---|---|---|---|---|
| 001 | 001 | PIANO | `Dark Synth Pian` | Jr-106 | `JUNO` |
| 002 | 001 | PIANO | `Mellow Piano` | Jr-106 | `JUNO` |
| 003 | 001 | PIANO | `PIANO` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 004 | 001 | PIANO | `Piano 1` | Jr-106 | `JUNO` |
| 005 | 001 | PIANO | `Piano 2` | Jr-106 | `JUNO` |
| 006 | 001 | PIANO | `PIANO 4` | DX7 (smk37_open) | `DX7` |
| 007 | 001 | PIANO | `PIANO 5` | DX7 (smk37_open) | `DX7` |
| 008 | 001 | PIANO | `PIANO 6` | DX7 (smk37_open) | `DX7` |
| 009 | 001 | PIANO | `PIANO 7` | DX7 (smk37_open) | `DX7` |
| 010 | 001 | PIANO | `PIANO 8` | DX7 (smk37_open) | `DX7` |
| 011 | 001 | PIANO | `Piano I` | Jr-106 | `JUNO` |
| 012 | 001 | PIANO | `Piano II` | Jr-106 | `JUNO` |
| 013 | 001 | PIANO | `PIANO3` | DX7 (smk37_open) | `DX7` |
| 014 | 004 | PIANO | `Honky Tonk` | Jr-106 | `JUNO` |
| 015 | 005 | PIANO | `Chime Piano` | Jr-106 | `JUNO` |
| 016 | 005 | PIANO | `E Piano I` | Jr-106 | `JUNO` |
| 017 | 005 | PIANO | `E Piano II` | Jr-106 | `JUNO` |
| 018 | 005 | PIANO | `E Piano Trem` | Jr-106 | `JUNO` |
| 019 | 005 | PIANO | `Space Piano` | Jr-106 | `JUNO` |
| 020 | 005 | PIANO | `Toy Rhodes` | Jr-106 | `JUNO` |
| 021 | 007 | PIANO | `Harpsichord` | Jr-106 | `JUNO` |
| 022 | 007 | PIANO | `Harpsichord 1` | Jr-106 | `JUNO` |
| 023 | 007 | PIANO | `Harpsichord 2` | Jr-106 | `JUNO` |
| 024 | 007 | PIANO | `Harpsichord I` | Jr-106 | `JUNO` |
| 025 | 008 | PIANO | `Clav I` | Jr-106 | `JUNO` |
| 026 | 008 | PIANO | `Clav II` | Jr-106 | `JUNO` |
| 027 | 008 | PIANO | `Clav.` | Jr-106 | `JUNO` |
| 028 | 008 | PIANO | `Clavichord 1` | Jr-106 | `JUNO` |
| 029 | 008 | PIANO | `Clavichord 2` | Jr-106 | `JUNO` |
| 030 | 009 | CHROMATIC | `Celesta` | Jr-106 | `JUNO` |
| 031 | 009 | CHROMATIC | `Celeste` | Jr-106 | `JUNO` |
| 032 | 010 | CHROMATIC | `Glockenspiel` | Jr-106 | `JUNO` |
| 033 | 012 | CHROMATIC | `Chorus Vibes` | Jr-106 | `JUNO` |
| 034 | 013 | CHROMATIC | `MARIMBA` | Felucca/winampFM | `PHYS` |
| 035 | 014 | CHROMATIC | `Xylophone` | Jr-106 | `JUNO` |
| 036 | 015 | CHROMATIC | `BELL` | Felucca/winampFM | `PHASE` |
| 037 | 015 | CHROMATIC | `BELL TREE` | Felucca/winampFM | `PHYS` |
| 038 | 015 | CHROMATIC | `Chorus Bell 2` | Jr-106 | `JUNO` |
| 039 | 015 | CHROMATIC | `Chorused Bell` | Jr-106 | `JUNO` |
| 040 | 015 | CHROMATIC | `CLANG BELL` | DX7 (smk37_open) | `DX7` |
| 041 | 015 | CHROMATIC | `Clock Chimes` | Jr-106 | `JUNO` |
| 042 | 015 | CHROMATIC | `ELECT.GONG` | DX7 (smk37_open) | `DX7` |
| 043 | 015 | CHROMATIC | `FROGBELL` | DX7 (smk37_open) | `DX7` |
| 044 | 015 | CHROMATIC | `GAMALONG` | DX7 (smk37_open) | `DX7` |
| 045 | 015 | CHROMATIC | `Gong` | Jr-106 | `JUNO` |
| 046 | 015 | CHROMATIC | `High Bells` | Jr-106 | `JUNO` |
| 047 | 015 | CHROMATIC | `Organ Bell` | Jr-106 | `JUNO` |
| 048 | 015 | CHROMATIC | `Ping Bell` | Jr-106 | `JUNO` |
| 049 | 015 | CHROMATIC | `Pluck Bell` | Jr-106 | `JUNO` |
| 050 | 015 | CHROMATIC | `RING BELL` | Felucca/winampFM | `TRIO` |
| 051 | 015 | CHROMATIC | `Space Chimes` | Jr-106 | `JUNO` |
| 052 | 015 | CHROMATIC | `TUB BELLS` | DX7 (smk37_open) | `DX7` |
| 053 | 016 | CHROMATIC | `KALIMBA` | DX7 (smk37_open) | `DX7` |
| 054 | 017 | ORGAN | `BALLAD` | Organvave | `ORGAN` |
| 055 | 017 | ORGAN | `BLUES` | Organvave | `ORGAN` |
| 056 | 017 | ORGAN | `BRASS HORN` | Organvave | `ORGAN` |
| 057 | 017 | ORGAN | `Brassy Organ` | Jr-106 | `JUNO` |
| 058 | 017 | ORGAN | `BRIGHT` | Organvave | `ORGAN` |
| 059 | 017 | ORGAN | `CATHEDRAL` | Organvave | `ORGAN` |
| 060 | 017 | ORGAN | `Combo Organ` | Jr-106 | `JUNO` |
| 061 | 017 | ORGAN | `Combo Organ I` | Jr-106 | `JUNO` |
| 062 | 017 | ORGAN | `Combo Organ II` | Jr-106 | `JUNO` |
| 063 | 017 | ORGAN | `Combo Organ III` | Jr-106 | `JUNO` |
| 064 | 017 | ORGAN | `DIRTY BLUES` | Organvave | `ORGAN` |
| 065 | 017 | ORGAN | `Drawbar Organ` | Jr-106 | `JUNO` |
| 066 | 017 | ORGAN | `ECHO SWELL` | Organvave | `ORGAN` |
| 067 | 017 | ORGAN | `EDGY LEAD` | Organvave | `ORGAN` |
| 068 | 017 | ORGAN | `Frontier Organ` | Jr-106 | `JUNO` |
| 069 | 017 | ORGAN | `FULL ORGAN` | Organvave | `ORGAN` |
| 070 | 017 | ORGAN | `FUZZ ORGAN` | Organvave | `ORGAN` |
| 071 | 017 | ORGAN | `GOSPEL` | Organvave | `ORGAN` |
| 072 | 017 | ORGAN | `HALL WASH` | Organvave | `ORGAN` |
| 073 | 017 | ORGAN | `JAZZ B3` | Organvave | `ORGAN` |
| 074 | 017 | ORGAN | `JAZZ WALK` | Organvave | `ORGAN` |
| 075 | 017 | ORGAN | `LATIN BOSS` | Organvave | `ORGAN` |
| 076 | 017 | ORGAN | `MR. GARNER` | Organvave | `ORGAN` |
| 077 | 017 | ORGAN | `ORGAN` | Felucca/winampFM | `PHASE` |
| 078 | 017 | ORGAN | `Organ 1` | Jr-106 | `JUNO` |
| 079 | 017 | ORGAN | `Organ 2` | Jr-106 | `JUNO` |
| 080 | 017 | ORGAN | `Organ 3` | Jr-106 | `JUNO` |
| 081 | 017 | ORGAN | `ORGAN 4` | DX7 (smk37_open) | `DX7` |
| 082 | 017 | ORGAN | `ORGAN 5` | DX7 (smk37_open) | `DX7` |
| 083 | 017 | ORGAN | `ORGAN 6` | DX7 (smk37_open) | `DX7` |
| 084 | 017 | ORGAN | `ORGAN 7` | DX7 (smk37_open) | `DX7` |
| 085 | 017 | ORGAN | `ORGAN 8` | DX7 (smk37_open) | `DX7` |
| 086 | 017 | ORGAN | `Organ I` | Jr-106 | `JUNO` |
| 087 | 017 | ORGAN | `Organ II` | Jr-106 | `JUNO` |
| 088 | 017 | ORGAN | `PICCOLO` | Organvave | `ORGAN` |
| 089 | 017 | ORGAN | `Pipe Organ` | Jr-106 | `JUNO` |
| 090 | 017 | ORGAN | `Reedy Organ` | Jr-106 | `JUNO` |
| 091 | 017 | ORGAN | `RHYTHM SOUL` | Organvave | `ORGAN` |
| 092 | 017 | ORGAN | `SLOW BALLAD` | Organvave | `ORGAN` |
| 093 | 017 | ORGAN | `SOLEMN` | Organvave | `ORGAN` |
| 094 | 017 | ORGAN | `SOUL` | Organvave | `ORGAN` |
| 095 | 017 | ORGAN | `SPLIT BASS` | Organvave | `ORGAN` |
| 096 | 017 | ORGAN | `SPLIT JAZZ` | Organvave | `ORGAN` |
| 097 | 017 | ORGAN | `SPLIT PAD` | Organvave | `ORGAN` |
| 098 | 017 | ORGAN | `SPLIT SOUL` | Organvave | `ORGAN` |
| 099 | 017 | ORGAN | `STRING ORGAN` | Organvave | `ORGAN` |
| 100 | 017 | ORGAN | `SUB BASS` | Organvave | `ORGAN` |
| 101 | 017 | ORGAN | `SWEET` | Organvave | `ORGAN` |
| 102 | 017 | ORGAN | `Synth Organ` | Jr-106 | `JUNO` |
| 103 | 017 | ORGAN | `TREMOLO` | Organvave | `ORGAN` |
| 104 | 017 | ORGAN | `TWANG` | Organvave | `ORGAN` |
| 105 | 017 | ORGAN | `WARM TUBE` | Organvave | `ORGAN` |
| 106 | 017 | ORGAN | `WHISPER` | Organvave | `ORGAN` |
| 107 | 017 | ORGAN | `WHISTLE` | Organvave | `ORGAN` |
| 108 | 018 | ORGAN | `PERC BRIGHT` | Organvave | `ORGAN` |
| 109 | 018 | ORGAN | `PERC GOSPEL` | Organvave | `ORGAN` |
| 110 | 018 | ORGAN | `PERC JAZZ` | Organvave | `ORGAN` |
| 111 | 019 | ORGAN | `ROCK` | Organvave | `ORGAN` |
| 112 | 019 | ORGAN | `SOFT ROCK` | Organvave | `ORGAN` |
| 113 | 019 | ORGAN | `SPLIT ROCK` | Organvave | `ORGAN` |
| 114 | 020 | ORGAN | `PSALM` | Organvave | `ORGAN` |
| 115 | 021 | ORGAN | `REED` | Organvave | `ORGAN` |
| 116 | 022 | ORGAN | `MUSETTE` | Organvave | `ORGAN` |
| 117 | 025 | GUITAR | `Bass Pluck` | Jr-106 | `JUNO` |
| 118 | 025 | GUITAR | `Bright Pluck` | Jr-106 | `JUNO` |
| 119 | 025 | GUITAR | `Dark Pluck` | Jr-106 | `JUNO` |
| 120 | 025 | GUITAR | `Donald Pluck` | Jr-106 | `JUNO` |
| 121 | 025 | GUITAR | `Flamenco Guitar` | Jr-106 | `JUNO` |
| 122 | 025 | GUITAR | `Guitar` | Jr-106 | `JUNO` |
| 123 | 025 | GUITAR | `GUITAR 1` | DX7 (smk37_open) | `DX7` |
| 124 | 025 | GUITAR | `GUITAR 2` | DX7 (smk37_open) | `DX7` |
| 125 | 025 | GUITAR | `GUITAR 3` | DX7 (smk37_open) | `DX7` |
| 126 | 025 | GUITAR | `GUITAR 4` | DX7 (smk37_open) | `DX7` |
| 127 | 025 | GUITAR | `GUITAR 5` | DX7 (smk37_open) | `DX7` |
| 128 | 025 | GUITAR | `GUITAR 6` | DX7 (smk37_open) | `DX7` |
| 129 | 025 | GUITAR | `GUITAR 7` | DX7 (smk37_open) | `DX7` |
| 130 | 025 | GUITAR | `GUITAR 8` | DX7 (smk37_open) | `DX7` |
| 131 | 025 | GUITAR | `Nylon Guitar` | Jr-106 | `JUNO` |
| 132 | 025 | GUITAR | `Perc Pluck` | Jr-106 | `JUNO` |
| 133 | 025 | GUITAR | `PLUCK` | Felucca/winampFM | `ANALOG` |
| 134 | 025 | GUITAR | `Pluck I` | Jr-106 | `JUNO` |
| 135 | 025 | GUITAR | `Pluck II` | Jr-106 | `JUNO` |
| 136 | 025 | GUITAR | `Pluck Sweep` | Jr-106 | `JUNO` |
| 137 | 031 | GUITAR | `DS GUITAR1` | DX7 (smk37_open) | `DX7` |
| 138 | 031 | GUITAR | `DS GUITAR2` | DX7 (smk37_open) | `DX7` |
| 139 | 031 | GUITAR | `DS GUITAR3` | DX7 (smk37_open) | `DX7` |
| 140 | 031 | GUITAR | `DS GUITAR4` | DX7 (smk37_open) | `DX7` |
| 141 | 031 | GUITAR | `DS GUITAR5` | DX7 (smk37_open) | `DX7` |
| 142 | 031 | GUITAR | `DS GUITAR6` | DX7 (smk37_open) | `DX7` |
| 143 | 031 | GUITAR | `DS GUITAR7` | DX7 (smk37_open) | `DX7` |
| 144 | 033 | BASS | `Bass 1` | Jr-106 | `JUNO` |
| 145 | 033 | BASS | `Bass 2` | Jr-106 | `JUNO` |
| 146 | 033 | BASS | `BASS 3` | DX7 (smk37_open) | `DX7` |
| 147 | 033 | BASS | `BASS 4` | DX7 (smk37_open) | `DX7` |
| 148 | 033 | BASS | `BASS 5` | DX7 (smk37_open) | `DX7` |
| 149 | 033 | BASS | `BASS 6` | DX7 (smk37_open) | `DX7` |
| 150 | 033 | BASS | `BASS 7` | DX7 (smk37_open) | `DX7` |
| 151 | 033 | BASS | `BASS 8` | DX7 (smk37_open) | `DX7` |
| 152 | 033 | BASS | `Bass Clarinet` | Jr-106 | `JUNO` |
| 153 | 033 | BASS | `Bassoon` | Jr-106 | `JUNO` |
| 154 | 033 | BASS | `Funk Bass` | Jr-106 | `JUNO` |
| 155 | 033 | BASS | `Meow Bass` | Jr-106 | `JUNO` |
| 156 | 033 | BASS | `OW Bass` | Jr-106 | `JUNO` |
| 157 | 033 | BASS | `Pedal Bass` | Jr-106 | `JUNO` |
| 158 | 033 | BASS | `SQR BASS` | Felucca/winampFM | `ANALOG` |
| 159 | 033 | BASS | `String Bass` | Jr-106 | `JUNO` |
| 160 | 033 | BASS | `Synth Bass` | Jr-106 | `JUNO` |
| 161 | 033 | BASS | `Synth Bass I` | Jr-106 | `JUNO` |
| 162 | 033 | BASS | `Synth Bass II` | Jr-106 | `JUNO` |
| 163 | 033 | BASS | `WAVE BASS` | Felucca/winampFM | `LOFI` |
| 164 | 033 | BASS | `WOW BASS` | Felucca/winampFM | `VOICE` |
| 165 | 039 | BASS | `ACID` | Felucca/winampFM | `ANALOG` |
| 166 | 039 | BASS | `FAT BASS` | Felucca/winampFM | `TRIO` |
| 167 | 039 | BASS | `SYN BASS1` | DX7 (smk37_open) | `DX7` |
| 168 | 039 | BASS | `SYN BASS2` | DX7 (smk37_open) | `DX7` |
| 169 | 039 | BASS | `SYN BASS3` | DX7 (smk37_open) | `DX7` |
| 170 | 039 | BASS | `SYN BASS4` | DX7 (smk37_open) | `DX7` |
| 171 | 039 | BASS | `SYN BASS5` | DX7 (smk37_open) | `DX7` |
| 172 | 039 | BASS | `SYN BASS6` | DX7 (smk37_open) | `DX7` |
| 173 | 039 | BASS | `SYN BASS7` | DX7 (smk37_open) | `DX7` |
| 174 | 039 | BASS | `SYN BASS8` | DX7 (smk37_open) | `DX7` |
| 175 | 041 | STRINGS | `Violin` | Jr-106 | `JUNO` |
| 176 | 041 | STRINGS | `Violin (high)` | Jr-106 | `JUNO` |
| 177 | 041 | STRINGS | `Violine` | Jr-106 | `JUNO` |
| 178 | 046 | STRINGS | `Pizzicato` | Jr-106 | `JUNO` |
| 179 | 046 | STRINGS | `Pizzicato 1` | Jr-106 | `JUNO` |
| 180 | 046 | STRINGS | `Pizzicato 2` | Jr-106 | `JUNO` |
| 181 | 047 | STRINGS | `Harp` | Jr-106 | `JUNO` |
| 182 | 047 | STRINGS | `Sharp Reed` | Jr-106 | `JUNO` |
| 183 | 047 | STRINGS | `Space Harp` | Jr-106 | `JUNO` |
| 184 | 047 | STRINGS | `Synth Harp` | Jr-106 | `JUNO` |
| 185 | 048 | STRINGS | `Timpani` | Jr-106 | `JUNO` |
| 186 | 049 | STRINGS | `Brass & Strings` | Jr-106 | `JUNO` |
| 187 | 049 | STRINGS | `DRONE STRING` | Felucca/winampFM | `PHYS` |
| 188 | 049 | STRINGS | `High Strings` | Jr-106 | `JUNO` |
| 189 | 049 | STRINGS | `Low Dark String` | Jr-106 | `JUNO` |
| 190 | 049 | STRINGS | `Low Strings` | Jr-106 | `JUNO` |
| 191 | 049 | STRINGS | `Mid Strings` | Jr-106 | `JUNO` |
| 192 | 049 | STRINGS | `Moving Strings` | Jr-106 | `JUNO` |
| 193 | 049 | STRINGS | `Orchestral Pad` | Jr-106 | `JUNO` |
| 194 | 049 | STRINGS | `PWM STR` | Felucca/winampFM | `ANALOG` |
| 195 | 049 | STRINGS | `Staccato String` | Jr-106 | `JUNO` |
| 196 | 049 | STRINGS | `STRING` | Felucca/winampFM | `PHASE` |
| 197 | 049 | STRINGS | `STRING 1` | DX7 (smk37_open) | `DX7` |
| 198 | 049 | STRINGS | `STRING 2` | DX7 (smk37_open) | `DX7` |
| 199 | 049 | STRINGS | `STRING 3` | DX7 (smk37_open) | `DX7` |
| 200 | 049 | STRINGS | `STRING 4` | DX7 (smk37_open) | `DX7` |
| 201 | 049 | STRINGS | `STRING 5` | DX7 (smk37_open) | `DX7` |
| 202 | 049 | STRINGS | `STRING 6` | DX7 (smk37_open) | `DX7` |
| 203 | 049 | STRINGS | `STRING 7` | DX7 (smk37_open) | `DX7` |
| 204 | 049 | STRINGS | `STRING 8` | DX7 (smk37_open) | `DX7` |
| 205 | 049 | STRINGS | `Strings` | Jr-106 | `JUNO` |
| 206 | 049 | STRINGS | `Strings 1` | Jr-106 | `JUNO` |
| 207 | 049 | STRINGS | `Strings 2` | Jr-106 | `JUNO` |
| 208 | 049 | STRINGS | `Strings 3` | Jr-106 | `JUNO` |
| 209 | 049 | STRINGS | `Strings III` | Jr-106 | `JUNO` |
| 210 | 049 | STRINGS | `Strum` | Jr-106 | `JUNO` |
| 211 | 053 | STRINGS | `CHIP CHOIR` | Felucca/winampFM | `TRIO` |
| 212 | 053 | STRINGS | `Choir` | Jr-106 | `JUNO` |
| 213 | 053 | STRINGS | `CHOIR AAH` | Felucca/winampFM | `VOICE` |
| 214 | 053 | STRINGS | `VOICE 1` | DX7 (smk37_open) | `DX7` |
| 215 | 053 | STRINGS | `VOICE 2` | DX7 (smk37_open) | `DX7` |
| 216 | 053 | STRINGS | `VOICE 3` | DX7 (smk37_open) | `DX7` |
| 217 | 053 | STRINGS | `VOICE 4` | DX7 (smk37_open) | `DX7` |
| 218 | 053 | STRINGS | `VOICE 5` | DX7 (smk37_open) | `DX7` |
| 219 | 053 | STRINGS | `VOICE 6` | DX7 (smk37_open) | `DX7` |
| 220 | 053 | STRINGS | `VOICE 7` | DX7 (smk37_open) | `DX7` |
| 221 | 053 | STRINGS | `VOICE 8` | DX7 (smk37_open) | `DX7` |
| 222 | 053 | STRINGS | `VOX LEAD` | Felucca/winampFM | `VOICE` |
| 223 | 057 | BRASS | `Piccolo Trumpet` | Jr-106 | `JUNO` |
| 224 | 057 | BRASS | `Solo Trumpet` | Jr-106 | `JUNO` |
| 225 | 057 | BRASS | `Trumpet` | Jr-106 | `JUNO` |
| 226 | 059 | BRASS | `Tuba` | Jr-106 | `JUNO` |
| 227 | 061 | BRASS | `English Horn` | Jr-106 | `JUNO` |
| 228 | 061 | BRASS | `Flute / Horn` | Jr-106 | `JUNO` |
| 229 | 061 | BRASS | `Horn` | Jr-106 | `JUNO` |
| 230 | 062 | BRASS | `Brass` | Jr-106 | `JUNO` |
| 231 | 062 | BRASS | `BRASS 1` | DX7 (smk37_open) | `DX7` |
| 232 | 062 | BRASS | `BRASS 2` | DX7 (smk37_open) | `DX7` |
| 233 | 062 | BRASS | `BRASS 3` | DX7 (smk37_open) | `DX7` |
| 234 | 062 | BRASS | `BRASS 4` | DX7 (smk37_open) | `DX7` |
| 235 | 062 | BRASS | `BRASS 5` | DX7 (smk37_open) | `DX7` |
| 236 | 062 | BRASS | `BRASS 6` | DX7 (smk37_open) | `DX7` |
| 237 | 062 | BRASS | `BRASS 7` | DX7 (smk37_open) | `DX7` |
| 238 | 062 | BRASS | `BRASS 8` | DX7 (smk37_open) | `DX7` |
| 239 | 062 | BRASS | `Brass Ensemble` | Jr-106 | `JUNO` |
| 240 | 062 | BRASS | `Brass III` | Jr-106 | `JUNO` |
| 241 | 062 | BRASS | `Brass Swell` | Jr-106 | `JUNO` |
| 242 | 062 | BRASS | `Fanfare` | Jr-106 | `JUNO` |
| 243 | 062 | BRASS | `Fanfare Brass` | Jr-106 | `JUNO` |
| 244 | 062 | BRASS | `High Brass` | Jr-106 | `JUNO` |
| 245 | 062 | BRASS | `Mellow Legato B` | Jr-106 | `JUNO` |
| 246 | 062 | BRASS | `Phase Brass` | Jr-106 | `JUNO` |
| 247 | 062 | BRASS | `Synth Brass` | Jr-106 | `JUNO` |
| 248 | 062 | BRASS | `Wah Brass` | Jr-106 | `JUNO` |
| 249 | 066 | REED/PIPE | `SAX` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 250 | 069 | REED/PIPE | `Oboe` | Jr-106 | `JUNO` |
| 251 | 072 | REED/PIPE | `Clarinet` | Jr-106 | `JUNO` |
| 252 | 074 | REED/PIPE | `FLUTE` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 253 | 074 | REED/PIPE | `Flutes` | Jr-106 | `JUNO` |
| 254 | 082 | SYN LEAD | `Accordion` | Jr-106 | `JUNO` |
| 255 | 082 | SYN LEAD | `ARP 8BIT` | Felucca/winampFM | `LOFI` |
| 256 | 082 | SYN LEAD | `ARP LEAD` | Felucca/winampFM | `TRIO` |
| 257 | 082 | SYN LEAD | `B-3` | Jr-106 | `JUNO` |
| 258 | 082 | SYN LEAD | `B-3 #2` | Jr-106 | `JUNO` |
| 259 | 082 | SYN LEAD | `BDWHOCARES` | DX7 (smk37_open) | `DX7` |
| 260 | 082 | SYN LEAD | `BI   BEN` | DX7 (smk37_open) | `DX7` |
| 261 | 082 | SYN LEAD | `Blip Lead` | Jr-106 | `JUNO` |
| 262 | 082 | SYN LEAD | `Blizzard` | Jr-106 | `JUNO` |
| 263 | 082 | SYN LEAD | `BOWED METAL` | Felucca/winampFM | `PHYS` |
| 264 | 082 | SYN LEAD | `BOWOAN` | DX7 (smk37_open) | `DX7` |
| 265 | 082 | SYN LEAD | `Caverns` | Jr-106 | `JUNO` |
| 266 | 082 | SYN LEAD | `Chopper Chord` | Jr-106 | `JUNO` |
| 267 | 082 | SYN LEAD | `Chorus Funk` | Jr-106 | `JUNO` |
| 268 | 082 | SYN LEAD | `Chunky Chorus` | Jr-106 | `JUNO` |
| 269 | 082 | SYN LEAD | `Contact Wah` | Jr-106 | `JUNO` |
| 270 | 082 | SYN LEAD | `Dark Ensemble` | Jr-106 | `JUNO` |
| 271 | 082 | SYN LEAD | `Duke Lead` | Jr-106 | `JUNO` |
| 272 | 082 | SYN LEAD | `Dust Storm` | Jr-106 | `JUNO` |
| 273 | 082 | SYN LEAD | `Effect Sound 1` | Jr-106 | `JUNO` |
| 274 | 082 | SYN LEAD | `Effect Sound 2` | Jr-106 | `JUNO` |
| 275 | 082 | SYN LEAD | `Effect Sound 3` | Jr-106 | `JUNO` |
| 276 | 082 | SYN LEAD | `Ethereal` | Jr-106 | `JUNO` |
| 277 | 082 | SYN LEAD | `Forbidden Plane` | Jr-106 | `JUNO` |
| 278 | 082 | SYN LEAD | `Froggy` | Jr-106 | `JUNO` |
| 279 | 082 | SYN LEAD | `Funk` | Jr-106 | `JUNO` |
| 280 | 082 | SYN LEAD | `Funky I` | Jr-106 | `JUNO` |
| 281 | 082 | SYN LEAD | `Funky II` | Jr-106 | `JUNO` |
| 282 | 082 | SYN LEAD | `Funky III` | Jr-106 | `JUNO` |
| 283 | 082 | SYN LEAD | `Funny Cat` | Jr-106 | `JUNO` |
| 284 | 082 | SYN LEAD | `FX Rise 1` | Jr-106 | `JUNO` |
| 285 | 082 | SYN LEAD | `FX Rise 2` | Jr-106 | `JUNO` |
| 286 | 082 | SYN LEAD | `Glassy Wah` | Jr-106 | `JUNO` |
| 287 | 082 | SYN LEAD | `Going Up` | Jr-106 | `JUNO` |
| 288 | 082 | SYN LEAD | `Hammer Lead` | Jr-106 | `JUNO` |
| 289 | 082 | SYN LEAD | `Hand Claps` | Jr-106 | `JUNO` |
| 290 | 082 | SYN LEAD | `Harmonica` | Jr-106 | `JUNO` |
| 291 | 082 | SYN LEAD | `Init` | Jr-106 | `JUNO` |
| 292 | 082 | SYN LEAD | `Lead I` | Jr-106 | `JUNO` |
| 293 | 082 | SYN LEAD | `Lead II` | Jr-106 | `JUNO` |
| 294 | 082 | SYN LEAD | `Lead III` | Jr-106 | `JUNO` |
| 295 | 082 | SYN LEAD | `Lunar Landers` | Jr-106 | `JUNO` |
| 296 | 082 | SYN LEAD | `Lute` | Jr-106 | `JUNO` |
| 297 | 082 | SYN LEAD | `Martian Chord` | Jr-106 | `JUNO` |
| 298 | 082 | SYN LEAD | `Melodic Taps` | Jr-106 | `JUNO` |
| 299 | 082 | SYN LEAD | `MONO M` | DX7 (smk37_open) | `DX7` |
| 300 | 082 | SYN LEAD | `MONO Z` | DX7 (smk37_open) | `DX7` |
| 301 | 082 | SYN LEAD | `Mysterious Inve` | Jr-106 | `JUNO` |
| 302 | 082 | SYN LEAD | `Neg Lead` | Jr-106 | `JUNO` |
| 303 | 082 | SYN LEAD | `Owgan` | Jr-106 | `JUNO` |
| 304 | 082 | SYN LEAD | `Perc Sound 1` | Jr-106 | `JUNO` |
| 305 | 082 | SYN LEAD | `Perc Sound 2` | Jr-106 | `JUNO` |
| 306 | 082 | SYN LEAD | `Phase Combo` | Jr-106 | `JUNO` |
| 307 | 082 | SYN LEAD | `Phase Ensemble` | Jr-106 | `JUNO` |
| 308 | 082 | SYN LEAD | `Popcorn` | Jr-106 | `JUNO` |
| 309 | 082 | SYN LEAD | `PULSE LD` | Felucca/winampFM | `LOFI` |
| 310 | 082 | SYN LEAD | `PWM Chorus` | Jr-106 | `JUNO` |
| 311 | 082 | SYN LEAD | `RAVE` | Felucca/winampFM | `ANALOG` |
| 312 | 082 | SYN LEAD | `Recorder` | Jr-106 | `JUNO` |
| 313 | 082 | SYN LEAD | `Reed 1` | Jr-106 | `JUNO` |
| 314 | 082 | SYN LEAD | `Reed 2` | Jr-106 | `JUNO` |
| 315 | 082 | SYN LEAD | `Reed 3` | Jr-106 | `JUNO` |
| 316 | 082 | SYN LEAD | `Repeater` | Jr-106 | `JUNO` |
| 317 | 082 | SYN LEAD | `RESO` | Felucca/winampFM | `PHASE` |
| 318 | 082 | SYN LEAD | `Resonance Funk` | Jr-106 | `JUNO` |
| 319 | 082 | SYN LEAD | `Resonant Rise` | Jr-106 | `JUNO` |
| 320 | 082 | SYN LEAD | `Rocket Men` | Jr-106 | `JUNO` |
| 321 | 082 | SYN LEAD | `Rolling Wah` | Jr-106 | `JUNO` |
| 322 | 082 | SYN LEAD | `SAW EM UP` | DX7 (smk37_open) | `DX7` |
| 323 | 082 | SYN LEAD | `SAW EM UP2` | DX7 (smk37_open) | `DX7` |
| 324 | 082 | SYN LEAD | `SAW EM UP3` | DX7 (smk37_open) | `DX7` |
| 325 | 082 | SYN LEAD | `SAW LEAD` | Felucca/winampFM | `ANALOG` |
| 326 | 082 | SYN LEAD | `Shaker` | Jr-106 | `JUNO` |
| 327 | 082 | SYN LEAD | `SINE KEY` | Felucca/winampFM | `ANALOG` |
| 328 | 082 | SYN LEAD | `STEP LEAD` | Felucca/winampFM | `LOFI` |
| 329 | 082 | SYN LEAD | `Sustainer` | Jr-106 | `JUNO` |
| 330 | 082 | SYN LEAD | `SYN LEAD 1` | DX7 (smk37_open) | `DX7` |
| 331 | 082 | SYN LEAD | `SYN LEAD 2` | DX7 (smk37_open) | `DX7` |
| 332 | 082 | SYN LEAD | `SYN LEAD 3` | DX7 (smk37_open) | `DX7` |
| 333 | 082 | SYN LEAD | `SYN LEAD 4` | DX7 (smk37_open) | `DX7` |
| 334 | 082 | SYN LEAD | `SYN LEAD 5` | DX7 (smk37_open) | `DX7` |
| 335 | 082 | SYN LEAD | `SYN LEAD 6` | DX7 (smk37_open) | `DX7` |
| 336 | 082 | SYN LEAD | `SYN LEAD 7` | DX7 (smk37_open) | `DX7` |
| 337 | 082 | SYN LEAD | `SYN LEAD 8` | DX7 (smk37_open) | `DX7` |
| 338 | 082 | SYN LEAD | `SYNC LEAD` | Felucca/winampFM | `TRIO` |
| 339 | 082 | SYN LEAD | `The Surge` | Jr-106 | `JUNO` |
| 340 | 082 | SYN LEAD | `Thud Wah` | Jr-106 | `JUNO` |
| 341 | 082 | SYN LEAD | `Thunder` | Jr-106 | `JUNO` |
| 342 | 082 | SYN LEAD | `TIMBALI` | DX7 (smk37_open) | `DX7` |
| 343 | 082 | SYN LEAD | `TORIMTORA2` | DX7 (smk37_open) | `DX7` |
| 344 | 082 | SYN LEAD | `UFO` | Jr-106 | `JUNO` |
| 345 | 082 | SYN LEAD | `Vulcan Turbos` | Jr-106 | `JUNO` |
| 346 | 082 | SYN LEAD | `Wah Release` | Jr-106 | `JUNO` |
| 347 | 082 | SYN LEAD | `WAVE LEAD` | Felucca/winampFM | `LOFI` |
| 348 | 082 | SYN LEAD | `WIRE` | Felucca/winampFM | `PHASE` |
| 349 | 083 | SYN LEAD | `Calliope` | Jr-106 | `JUNO` |
| 350 | 089 | SYN PAD | `CLOUD PAD` | Felucca/winampFM | `GRAIN` |
| 351 | 089 | SYN PAD | `FROZEN` | Felucca/winampFM | `GRAIN` |
| 352 | 089 | SYN PAD | `SOFT PAD` | Felucca/winampFM | `ANALOG` |
| 353 | 089 | SYN PAD | `SYN PAD 1` | DX7 (smk37_open) | `DX7` |
| 354 | 089 | SYN PAD | `SYN PAD 2` | DX7 (smk37_open) | `DX7` |
| 355 | 089 | SYN PAD | `SYN PAD 3` | DX7 (smk37_open) | `DX7` |
| 356 | 089 | SYN PAD | `SYN PAD 4` | DX7 (smk37_open) | `DX7` |
| 357 | 089 | SYN PAD | `SYN PAD 5` | DX7 (smk37_open) | `DX7` |
| 358 | 089 | SYN PAD | `SYN PAD 6` | DX7 (smk37_open) | `DX7` |
| 359 | 089 | SYN PAD | `SYN PAD 7` | DX7 (smk37_open) | `DX7` |
| 360 | 089 | SYN PAD | `SYN PAD 8` | DX7 (smk37_open) | `DX7` |
| 361 | 089 | SYN PAD | `Synth Pad` | Jr-106 | `JUNO` |
| 362 | 096 | SYN PAD | `Auto Noise Swee` | Jr-106 | `JUNO` |
| 363 | 096 | SYN PAD | `FX Sweep` | Jr-106 | `JUNO` |
| 364 | 096 | SYN PAD | `FX Sweep 1` | Jr-106 | `JUNO` |
| 365 | 096 | SYN PAD | `Mellow Sweep` | Jr-106 | `JUNO` |
| 366 | 096 | SYN PAD | `Noise Sweep` | Jr-106 | `JUNO` |
| 367 | 096 | SYN PAD | `Noise Sweep 2` | Jr-106 | `JUNO` |
| 368 | 096 | SYN PAD | `Slow Sweep` | Jr-106 | `JUNO` |
| 369 | 096 | SYN PAD | `Space Sweep` | Jr-106 | `JUNO` |
| 370 | 096 | SYN PAD | `Sweep I` | Jr-106 | `JUNO` |
| 371 | 096 | SYN PAD | `Sweep II` | Jr-106 | `JUNO` |
| 372 | 096 | SYN PAD | `Sweet Sweep` | Jr-106 | `JUNO` |
| 373 | 100 | SYN FX | `ECHO` | DX7 (smk37_open) | `DX7` |
| 374 | 100 | SYN FX | `GLITCH` | Felucca/winampFM | `GRAIN` |
| 375 | 100 | SYN FX | `SHIMMER` | Felucca/winampFM | `GRAIN` |
| 376 | 100 | SYN FX | `Space Sound 1` | Jr-106 | `JUNO` |
| 377 | 100 | SYN FX | `Space Sound 2` | Jr-106 | `JUNO` |
| 378 | 100 | SYN FX | `Space Sound 3` | Jr-106 | `JUNO` |
| 379 | 100 | SYN FX | `Space Swell` | Jr-106 | `JUNO` |
| 380 | 108 | ETHNIC | `Koto` | Jr-106 | `JUNO` |
| 381 | 112 | ETHNIC | `TIBET` | DX7 (smk37_open) | `DX7` |
| 382 | 115 | PERC/DRUMS | `STEEL DRUM` | DX7 (smk37_open) | `DX7` |
| 383 | 115 | PERC/DRUMS | `Steel Drums` | Jr-106 | `JUNO` |
| 384 | 116 | PERC/DRUMS | `BLOCK` | DX7 (smk37_open) | `DX7` |
| 385 | 118 | PERC/DRUMS | `CONGA` | DX7 (smk37_open) | `DX7` |
| 386 | 118 | PERC/DRUMS | `COWBELL` | DX7 (smk37_open) | `DX7` |
| 387 | 118 | PERC/DRUMS | `Drum Booms` | Jr-106 | `JUNO` |
| 388 | 118 | PERC/DRUMS | `FINGERCYM` | DX7 (smk37_open) | `DX7` |
| 389 | 118 | PERC/DRUMS | `HAND DRUM` | Felucca/winampFM | `PHYS` |
| 390 | 118 | PERC/DRUMS | `LOG DRUM` | DX7 (smk37_open) | `DX7` |
| 391 | 118 | PERC/DRUMS | `Snare Drum` | Jr-106 | `JUNO` |
| 392 | 118 | PERC/DRUMS | `Synth Drum` | Jr-106 | `JUNO` |
| 393 | 118 | PERC/DRUMS | `TAMBOURINE` | DX7 (smk37_open) | `DX7` |
| 394 | 118 | PERC/DRUMS | `Tom Toms` | Jr-106 | `JUNO` |
| 395 | 118 | PERC/DRUMS | `Tomita` | Jr-106 | `JUNO` |
| 396 | 118 | PERC/DRUMS | `TOMS` | Felucca/winampFM | `PHYS` |
| 397 | 122 | SFX | `Wind` | Jr-106 | `JUNO` |
| 398 | 122 | SFX | `WOODWIND 1` | DX7 (smk37_open) | `DX7` |
| 399 | 122 | SFX | `WOODWIND 2` | DX7 (smk37_open) | `DX7` |
| 400 | 122 | SFX | `WOODWIND 3` | DX7 (smk37_open) | `DX7` |
| 401 | 122 | SFX | `WOODWIND 4` | DX7 (smk37_open) | `DX7` |
| 402 | 122 | SFX | `WOODWIND 5` | DX7 (smk37_open) | `DX7` |
| 403 | 122 | SFX | `WOODWIND 6` | DX7 (smk37_open) | `DX7` |
| 404 | 122 | SFX | `WOODWIND 7` | DX7 (smk37_open) | `DX7` |
| 405 | 122 | SFX | `WOODWIND 8` | DX7 (smk37_open) | `DX7` |
| 406 | 123 | SFX | `Surf` | Jr-106 | `JUNO` |
| 407 | 123 | SFX | `Surf's Up` | Jr-106 | `JUNO` |
| 408 | 123 | SFX | `WAVES` | DX7 (smk37_open) | `DX7` |
| 409 | 126 | SFX | `Helicopter` | Jr-106 | `JUNO` |
| 410 | 128 | SFX | `ARCADE` | Felucca/winampFM | `NOISE` |
| 411 | 128 | SFX | `DESCENT` | DX7 (smk37_open) | `DX7` |
| 412 | 128 | SFX | `METAL` | Felucca/winampFM | `NOISE` |
| 413 | 128 | SFX | `RAIN` | Felucca/winampFM | `NOISE` |
| 414 | 128 | SFX | `SCRCH` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 415 | 128 | SFX | `WHAT IF` | DX7 (smk37_open) | `DX7` |
| 416 | 129 | PERC/DRUMS | `BRUSHES` | DX7 (smk37_open) | `DX7` |
| 417 | 129 | PERC/DRUMS | `DEEP KIT` | Felucca/winampFM | `DRUM` |
| 418 | 129 | PERC/DRUMS | `PERC KIT` | Felucca/winampFM | `DRUM` |
| 419 | 129 | PERC/DRUMS | `PERCUSSION` | DX7 (smk37_open) | `DX7` |
| 420 | 129 | PERC/DRUMS | `TIGHT KIT` | Felucca/winampFM | `DRUM` |
| 421–452 | 130 | USER | `U01`–`U32` | User Flash | `Any` |
