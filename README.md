# DrySynth37 (v1.0.1) — Unified Dry Synth Keyboard Firmware for M-Vave SMK-37 Elite

**DrySynth37 v1.0.1** turns the **M-Vave SMK-37 Elite** into a dedicated, pure **dry synth keyboard** with **389 curated, deduplicated factory sounds + 32 User Flash slots**, organized in a **deterministic General MIDI (GM) category order** (displays `DrySynth37 v1.0.1` on the startup splash screen).

It merges the synth engines and sound libraries from four open-source repositories—[`Jr-106`](https://github.com/fabiolopesmusic/Jr-106), [`organvave`](https://github.com/ruppert/organvave), [`winampFM`](https://github.com/hericdk/winampFM), and [`smk37_open`](https://github.com/m-vave/smk37_open)—while stripping out all sequencer/looper features and all audio effects (no delay, reverb, chorus, or master FX) for pure dry sound, maximum preset capacity, and instant live playability.

---

## Key Features

- **389 Unique Curated Factory Sounds + 32 User Slots:** One unified list sorted deterministically in **General MIDI (GM 001–129 + 130 USER)** order across 15 musical categories (`PIANO`, `CHROMATIC`, `ORGAN`, `GUITAR`, `BASS`, `STRINGS`, `BRASS`, `REED/PIPE`, `SYN LEAD`, `SYN PAD`, `SYN FX`, `ETHNIC`, `PERC/DRUMS`, `SFX`, `USER`).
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
| **`K8`** (Rightmost) | **Change Sound** (Previous / Next sound `#001`–`#421`) |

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
| 001 | 001 | PIANO | `Mellow Piano` | Jr-106 | `JUNO` |
| 002 | 001 | PIANO | `PIANO` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 003 | 001 | PIANO | `Piano 1` | Jr-106 | `JUNO` |
| 004 | 001 | PIANO | `Piano 2` | Jr-106 | `JUNO` |
| 005 | 001 | PIANO | `PIANO 4` | DX7 (smk37_open) | `DX7` |
| 006 | 001 | PIANO | `PIANO 5` | DX7 (smk37_open) | `DX7` |
| 007 | 001 | PIANO | `PIANO 6` | DX7 (smk37_open) | `DX7` |
| 008 | 001 | PIANO | `PIANO 7` | DX7 (smk37_open) | `DX7` |
| 009 | 001 | PIANO | `PIANO 8` | DX7 (smk37_open) | `DX7` |
| 010 | 001 | PIANO | `Piano I` | Jr-106 | `JUNO` |
| 011 | 001 | PIANO | `Piano II` | Jr-106 | `JUNO` |
| 012 | 001 | PIANO | `PIANO3` | DX7 (smk37_open) | `DX7` |
| 013 | 005 | PIANO | `E Piano I` | Jr-106 | `JUNO` |
| 014 | 005 | PIANO | `E Piano II` | Jr-106 | `JUNO` |
| 015 | 005 | PIANO | `E Piano Trem` | Jr-106 | `JUNO` |
| 016 | 005 | PIANO | `Space Piano` | Jr-106 | `JUNO` |
| 017 | 005 | PIANO | `Toy Rhodes` | Jr-106 | `JUNO` |
| 018 | 007 | PIANO | `Harpsichord` | Jr-106 | `JUNO` |
| 019 | 007 | PIANO | `Harpsichord 1` | Jr-106 | `JUNO` |
| 020 | 007 | PIANO | `Harpsichord 2` | Jr-106 | `JUNO` |
| 021 | 007 | PIANO | `Harpsichord I` | Jr-106 | `JUNO` |
| 022 | 008 | PIANO | `Clav I` | Jr-106 | `JUNO` |
| 023 | 008 | PIANO | `Clav II` | Jr-106 | `JUNO` |
| 024 | 008 | PIANO | `Clav.` | Jr-106 | `JUNO` |
| 025 | 008 | PIANO | `Clavichord 1` | Jr-106 | `JUNO` |
| 026 | 008 | PIANO | `Clavichord 2` | Jr-106 | `JUNO` |
| 027 | 009 | CHROMATIC | `Celesta` | Jr-106 | `JUNO` |
| 028 | 009 | CHROMATIC | `Celeste` | Jr-106 | `JUNO` |
| 029 | 010 | CHROMATIC | `Glockenspiel` | Jr-106 | `JUNO` |
| 030 | 012 | CHROMATIC | `Chorus Vibes` | Jr-106 | `JUNO` |
| 031 | 013 | CHROMATIC | `MARIMBA` | Felucca/winampFM | `PHYS` |
| 032 | 014 | CHROMATIC | `Xylophone` | Jr-106 | `JUNO` |
| 033 | 015 | CHROMATIC | `BELL` | Felucca/winampFM | `PHASE` |
| 034 | 015 | CHROMATIC | `BELL TREE` | Felucca/winampFM | `PHYS` |
| 035 | 015 | CHROMATIC | `Chorus Bell 2` | Jr-106 | `JUNO` |
| 036 | 015 | CHROMATIC | `Chorused Bell` | Jr-106 | `JUNO` |
| 037 | 015 | CHROMATIC | `CLANG BELL` | DX7 (smk37_open) | `DX7` |
| 038 | 015 | CHROMATIC | `Clock Chimes` | Jr-106 | `JUNO` |
| 039 | 015 | CHROMATIC | `ELECT.GONG` | DX7 (smk37_open) | `DX7` |
| 040 | 015 | CHROMATIC | `FROGBELL` | DX7 (smk37_open) | `DX7` |
| 041 | 015 | CHROMATIC | `Gong` | Jr-106 | `JUNO` |
| 042 | 015 | CHROMATIC | `High Bells` | Jr-106 | `JUNO` |
| 043 | 015 | CHROMATIC | `Organ Bell` | Jr-106 | `JUNO` |
| 044 | 015 | CHROMATIC | `Ping Bell` | Jr-106 | `JUNO` |
| 045 | 015 | CHROMATIC | `Pluck Bell` | Jr-106 | `JUNO` |
| 046 | 015 | CHROMATIC | `RING BELL` | Felucca/winampFM | `TRIO` |
| 047 | 015 | CHROMATIC | `Space Chimes` | Jr-106 | `JUNO` |
| 048 | 015 | CHROMATIC | `TUB BELLS` | DX7 (smk37_open) | `DX7` |
| 049 | 017 | ORGAN | `BALLAD` | Organvave | `ORGAN` |
| 050 | 017 | ORGAN | `BLUES` | Organvave | `ORGAN` |
| 051 | 017 | ORGAN | `BRASS HORN` | Organvave | `ORGAN` |
| 052 | 017 | ORGAN | `Brassy Organ` | Jr-106 | `JUNO` |
| 053 | 017 | ORGAN | `BRIGHT` | Organvave | `ORGAN` |
| 054 | 017 | ORGAN | `CATHEDRAL` | Organvave | `ORGAN` |
| 055 | 017 | ORGAN | `Combo Organ` | Jr-106 | `JUNO` |
| 056 | 017 | ORGAN | `Combo Organ III` | Jr-106 | `JUNO` |
| 057 | 017 | ORGAN | `Drawbar Organ` | Jr-106 | `JUNO` |
| 058 | 017 | ORGAN | `Frontier Organ` | Jr-106 | `JUNO` |
| 059 | 017 | ORGAN | `FULL ORGAN` | Organvave | `ORGAN` |
| 060 | 017 | ORGAN | `FUZZ ORGAN` | Organvave | `ORGAN` |
| 061 | 017 | ORGAN | `GOSPEL` | Organvave | `ORGAN` |
| 062 | 017 | ORGAN | `JAZZ B3` | Organvave | `ORGAN` |
| 063 | 017 | ORGAN | `JAZZ WALK` | Organvave | `ORGAN` |
| 064 | 017 | ORGAN | `LATIN BOSS` | Organvave | `ORGAN` |
| 065 | 017 | ORGAN | `MR. GARNER` | Organvave | `ORGAN` |
| 066 | 017 | ORGAN | `ORGAN` | Felucca/winampFM | `PHASE` |
| 067 | 017 | ORGAN | `Organ 1` | Jr-106 | `JUNO` |
| 068 | 017 | ORGAN | `Organ 2` | Jr-106 | `JUNO` |
| 069 | 017 | ORGAN | `Organ 3` | Jr-106 | `JUNO` |
| 070 | 017 | ORGAN | `ORGAN 5` | DX7 (smk37_open) | `DX7` |
| 071 | 017 | ORGAN | `ORGAN 6` | DX7 (smk37_open) | `DX7` |
| 072 | 017 | ORGAN | `ORGAN 7` | DX7 (smk37_open) | `DX7` |
| 073 | 017 | ORGAN | `Organ I` | Jr-106 | `JUNO` |
| 074 | 017 | ORGAN | `Organ II` | Jr-106 | `JUNO` |
| 075 | 017 | ORGAN | `Pipe Organ` | Jr-106 | `JUNO` |
| 076 | 017 | ORGAN | `Reedy Organ` | Jr-106 | `JUNO` |
| 077 | 017 | ORGAN | `SOUL` | Organvave | `ORGAN` |
| 078 | 017 | ORGAN | `SPLIT BASS` | Organvave | `ORGAN` |
| 079 | 017 | ORGAN | `STRING ORGAN` | Organvave | `ORGAN` |
| 080 | 017 | ORGAN | `SUB BASS` | Organvave | `ORGAN` |
| 081 | 017 | ORGAN | `SWEET` | Organvave | `ORGAN` |
| 082 | 017 | ORGAN | `Synth Organ` | Jr-106 | `JUNO` |
| 083 | 017 | ORGAN | `TREMOLO` | Organvave | `ORGAN` |
| 084 | 017 | ORGAN | `TWANG` | Organvave | `ORGAN` |
| 085 | 017 | ORGAN | `WHISPER` | Organvave | `ORGAN` |
| 086 | 017 | ORGAN | `WHISTLE` | Organvave | `ORGAN` |
| 087 | 018 | ORGAN | `PERC BRIGHT` | Organvave | `ORGAN` |
| 088 | 018 | ORGAN | `PERC GOSPEL` | Organvave | `ORGAN` |
| 089 | 018 | ORGAN | `PERC JAZZ` | Organvave | `ORGAN` |
| 090 | 019 | ORGAN | `ROCK` | Organvave | `ORGAN` |
| 091 | 020 | ORGAN | `PSALM` | Organvave | `ORGAN` |
| 092 | 021 | ORGAN | `REED` | Organvave | `ORGAN` |
| 093 | 022 | ORGAN | `MUSETTE` | Organvave | `ORGAN` |
| 094 | 025 | GUITAR | `Bass Pluck` | Jr-106 | `JUNO` |
| 095 | 025 | GUITAR | `Bright Pluck` | Jr-106 | `JUNO` |
| 096 | 025 | GUITAR | `Dark Pluck` | Jr-106 | `JUNO` |
| 097 | 025 | GUITAR | `Donald Pluck` | Jr-106 | `JUNO` |
| 098 | 025 | GUITAR | `Flamenco Guitar` | Jr-106 | `JUNO` |
| 099 | 025 | GUITAR | `Guitar` | Jr-106 | `JUNO` |
| 100 | 025 | GUITAR | `GUITAR 1` | DX7 (smk37_open) | `DX7` |
| 101 | 025 | GUITAR | `GUITAR 2` | DX7 (smk37_open) | `DX7` |
| 102 | 025 | GUITAR | `GUITAR 3` | DX7 (smk37_open) | `DX7` |
| 103 | 025 | GUITAR | `GUITAR 5` | DX7 (smk37_open) | `DX7` |
| 104 | 025 | GUITAR | `GUITAR 6` | DX7 (smk37_open) | `DX7` |
| 105 | 025 | GUITAR | `GUITAR 7` | DX7 (smk37_open) | `DX7` |
| 106 | 025 | GUITAR | `GUITAR 8` | DX7 (smk37_open) | `DX7` |
| 107 | 025 | GUITAR | `Nylon Guitar` | Jr-106 | `JUNO` |
| 108 | 025 | GUITAR | `Perc Pluck` | Jr-106 | `JUNO` |
| 109 | 025 | GUITAR | `PLUCK` | Felucca/winampFM | `ANALOG` |
| 110 | 025 | GUITAR | `Pluck I` | Jr-106 | `JUNO` |
| 111 | 025 | GUITAR | `Pluck II` | Jr-106 | `JUNO` |
| 112 | 025 | GUITAR | `Pluck Sweep` | Jr-106 | `JUNO` |
| 113 | 031 | GUITAR | `DS GUITAR1` | DX7 (smk37_open) | `DX7` |
| 114 | 031 | GUITAR | `DS GUITAR2` | DX7 (smk37_open) | `DX7` |
| 115 | 031 | GUITAR | `DS GUITAR3` | DX7 (smk37_open) | `DX7` |
| 116 | 031 | GUITAR | `DS GUITAR4` | DX7 (smk37_open) | `DX7` |
| 117 | 031 | GUITAR | `DS GUITAR6` | DX7 (smk37_open) | `DX7` |
| 118 | 031 | GUITAR | `DS GUITAR7` | DX7 (smk37_open) | `DX7` |
| 119 | 033 | BASS | `Bass 1` | Jr-106 | `JUNO` |
| 120 | 033 | BASS | `Bass 2` | Jr-106 | `JUNO` |
| 121 | 033 | BASS | `BASS 3` | DX7 (smk37_open) | `DX7` |
| 122 | 033 | BASS | `BASS 4` | DX7 (smk37_open) | `DX7` |
| 123 | 033 | BASS | `BASS 6` | DX7 (smk37_open) | `DX7` |
| 124 | 033 | BASS | `BASS 7` | DX7 (smk37_open) | `DX7` |
| 125 | 033 | BASS | `BASS 8` | DX7 (smk37_open) | `DX7` |
| 126 | 033 | BASS | `Bass Clarinet` | Jr-106 | `JUNO` |
| 127 | 033 | BASS | `Bassoon` | Jr-106 | `JUNO` |
| 128 | 033 | BASS | `Funk Bass` | Jr-106 | `JUNO` |
| 129 | 033 | BASS | `Meow Bass` | Jr-106 | `JUNO` |
| 130 | 033 | BASS | `OW Bass` | Jr-106 | `JUNO` |
| 131 | 033 | BASS | `Pedal Bass` | Jr-106 | `JUNO` |
| 132 | 033 | BASS | `SQR BASS` | Felucca/winampFM | `ANALOG` |
| 133 | 033 | BASS | `String Bass` | Jr-106 | `JUNO` |
| 134 | 033 | BASS | `Synth Bass` | Jr-106 | `JUNO` |
| 135 | 033 | BASS | `Synth Bass I` | Jr-106 | `JUNO` |
| 136 | 033 | BASS | `Synth Bass II` | Jr-106 | `JUNO` |
| 137 | 033 | BASS | `WAVE BASS` | Felucca/winampFM | `LOFI` |
| 138 | 033 | BASS | `WOW BASS` | Felucca/winampFM | `VOICE` |
| 139 | 039 | BASS | `ACID` | Felucca/winampFM | `ANALOG` |
| 140 | 039 | BASS | `FAT BASS` | Felucca/winampFM | `TRIO` |
| 141 | 039 | BASS | `SYN BASS1` | DX7 (smk37_open) | `DX7` |
| 142 | 039 | BASS | `SYN BASS2` | DX7 (smk37_open) | `DX7` |
| 143 | 039 | BASS | `SYN BASS3` | DX7 (smk37_open) | `DX7` |
| 144 | 039 | BASS | `SYN BASS4` | DX7 (smk37_open) | `DX7` |
| 145 | 039 | BASS | `SYN BASS5` | DX7 (smk37_open) | `DX7` |
| 146 | 039 | BASS | `SYN BASS6` | DX7 (smk37_open) | `DX7` |
| 147 | 039 | BASS | `SYN BASS7` | DX7 (smk37_open) | `DX7` |
| 148 | 039 | BASS | `SYN BASS8` | DX7 (smk37_open) | `DX7` |
| 149 | 041 | STRINGS | `Violin` | Jr-106 | `JUNO` |
| 150 | 041 | STRINGS | `Violin (high)` | Jr-106 | `JUNO` |
| 151 | 041 | STRINGS | `Violine` | Jr-106 | `JUNO` |
| 152 | 046 | STRINGS | `Pizzicato` | Jr-106 | `JUNO` |
| 153 | 046 | STRINGS | `Pizzicato 1` | Jr-106 | `JUNO` |
| 154 | 046 | STRINGS | `Pizzicato 2` | Jr-106 | `JUNO` |
| 155 | 047 | STRINGS | `Harp` | Jr-106 | `JUNO` |
| 156 | 047 | STRINGS | `Sharp Reed` | Jr-106 | `JUNO` |
| 157 | 047 | STRINGS | `Space Harp` | Jr-106 | `JUNO` |
| 158 | 047 | STRINGS | `Synth Harp` | Jr-106 | `JUNO` |
| 159 | 048 | STRINGS | `Timpani` | Jr-106 | `JUNO` |
| 160 | 049 | STRINGS | `Brass & Strings` | Jr-106 | `JUNO` |
| 161 | 049 | STRINGS | `DRONE STRING` | Felucca/winampFM | `PHYS` |
| 162 | 049 | STRINGS | `High Strings` | Jr-106 | `JUNO` |
| 163 | 049 | STRINGS | `Low Dark String` | Jr-106 | `JUNO` |
| 164 | 049 | STRINGS | `Low Strings` | Jr-106 | `JUNO` |
| 165 | 049 | STRINGS | `Moving Strings` | Jr-106 | `JUNO` |
| 166 | 049 | STRINGS | `Orchestral Pad` | Jr-106 | `JUNO` |
| 167 | 049 | STRINGS | `PWM STR` | Felucca/winampFM | `ANALOG` |
| 168 | 049 | STRINGS | `Staccato String` | Jr-106 | `JUNO` |
| 169 | 049 | STRINGS | `STRING` | Felucca/winampFM | `PHASE` |
| 170 | 049 | STRINGS | `STRING 1` | DX7 (smk37_open) | `DX7` |
| 171 | 049 | STRINGS | `STRING 2` | DX7 (smk37_open) | `DX7` |
| 172 | 049 | STRINGS | `STRING 3` | DX7 (smk37_open) | `DX7` |
| 173 | 049 | STRINGS | `STRING 4` | DX7 (smk37_open) | `DX7` |
| 174 | 049 | STRINGS | `STRING 5` | DX7 (smk37_open) | `DX7` |
| 175 | 049 | STRINGS | `STRING 6` | DX7 (smk37_open) | `DX7` |
| 176 | 049 | STRINGS | `STRING 7` | DX7 (smk37_open) | `DX7` |
| 177 | 049 | STRINGS | `Strings` | Jr-106 | `JUNO` |
| 178 | 049 | STRINGS | `Strings 1` | Jr-106 | `JUNO` |
| 179 | 049 | STRINGS | `Strings 2` | Jr-106 | `JUNO` |
| 180 | 049 | STRINGS | `Strings 3` | Jr-106 | `JUNO` |
| 181 | 049 | STRINGS | `Strings III` | Jr-106 | `JUNO` |
| 182 | 049 | STRINGS | `Strum` | Jr-106 | `JUNO` |
| 183 | 053 | STRINGS | `CHIP CHOIR` | Felucca/winampFM | `TRIO` |
| 184 | 053 | STRINGS | `Choir` | Jr-106 | `JUNO` |
| 185 | 053 | STRINGS | `CHOIR AAH` | Felucca/winampFM | `VOICE` |
| 186 | 053 | STRINGS | `VOICE 1` | DX7 (smk37_open) | `DX7` |
| 187 | 053 | STRINGS | `VOICE 4` | DX7 (smk37_open) | `DX7` |
| 188 | 053 | STRINGS | `VOICE 5` | DX7 (smk37_open) | `DX7` |
| 189 | 053 | STRINGS | `VOX LEAD` | Felucca/winampFM | `VOICE` |
| 190 | 057 | BRASS | `Piccolo Trumpet` | Jr-106 | `JUNO` |
| 191 | 057 | BRASS | `Solo Trumpet` | Jr-106 | `JUNO` |
| 192 | 057 | BRASS | `Trumpet` | Jr-106 | `JUNO` |
| 193 | 059 | BRASS | `Tuba` | Jr-106 | `JUNO` |
| 194 | 061 | BRASS | `English Horn` | Jr-106 | `JUNO` |
| 195 | 061 | BRASS | `Flute / Horn` | Jr-106 | `JUNO` |
| 196 | 061 | BRASS | `Horn` | Jr-106 | `JUNO` |
| 197 | 062 | BRASS | `Brass` | Jr-106 | `JUNO` |
| 198 | 062 | BRASS | `BRASS 2` | DX7 (smk37_open) | `DX7` |
| 199 | 062 | BRASS | `BRASS 3` | DX7 (smk37_open) | `DX7` |
| 200 | 062 | BRASS | `BRASS 4` | DX7 (smk37_open) | `DX7` |
| 201 | 062 | BRASS | `BRASS 5` | DX7 (smk37_open) | `DX7` |
| 202 | 062 | BRASS | `BRASS 6` | DX7 (smk37_open) | `DX7` |
| 203 | 062 | BRASS | `BRASS 7` | DX7 (smk37_open) | `DX7` |
| 204 | 062 | BRASS | `BRASS 8` | DX7 (smk37_open) | `DX7` |
| 205 | 062 | BRASS | `Brass Ensemble` | Jr-106 | `JUNO` |
| 206 | 062 | BRASS | `Brass III` | Jr-106 | `JUNO` |
| 207 | 062 | BRASS | `Brass Swell` | Jr-106 | `JUNO` |
| 208 | 062 | BRASS | `Fanfare` | Jr-106 | `JUNO` |
| 209 | 062 | BRASS | `Fanfare Brass` | Jr-106 | `JUNO` |
| 210 | 062 | BRASS | `High Brass` | Jr-106 | `JUNO` |
| 211 | 062 | BRASS | `Mellow Legato B` | Jr-106 | `JUNO` |
| 212 | 062 | BRASS | `Phase Brass` | Jr-106 | `JUNO` |
| 213 | 062 | BRASS | `Synth Brass` | Jr-106 | `JUNO` |
| 214 | 062 | BRASS | `Wah Brass` | Jr-106 | `JUNO` |
| 215 | 066 | REED/PIPE | `SAX` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 216 | 069 | REED/PIPE | `Oboe` | Jr-106 | `JUNO` |
| 217 | 072 | REED/PIPE | `Clarinet` | Jr-106 | `JUNO` |
| 218 | 074 | REED/PIPE | `FLUTE` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 219 | 074 | REED/PIPE | `Flutes` | Jr-106 | `JUNO` |
| 220 | 082 | SYN LEAD | `Accordion` | Jr-106 | `JUNO` |
| 221 | 082 | SYN LEAD | `ARP 8BIT` | Felucca/winampFM | `LOFI` |
| 222 | 082 | SYN LEAD | `ARP LEAD` | Felucca/winampFM | `TRIO` |
| 223 | 082 | SYN LEAD | `B-3` | Jr-106 | `JUNO` |
| 224 | 082 | SYN LEAD | `B-3 #2` | Jr-106 | `JUNO` |
| 225 | 082 | SYN LEAD | `BDWHOCARES` | DX7 (smk37_open) | `DX7` |
| 226 | 082 | SYN LEAD | `BI   BEN` | DX7 (smk37_open) | `DX7` |
| 227 | 082 | SYN LEAD | `Blip Lead` | Jr-106 | `JUNO` |
| 228 | 082 | SYN LEAD | `Blizzard` | Jr-106 | `JUNO` |
| 229 | 082 | SYN LEAD | `BOWED METAL` | Felucca/winampFM | `PHYS` |
| 230 | 082 | SYN LEAD | `BOWOAN` | DX7 (smk37_open) | `DX7` |
| 231 | 082 | SYN LEAD | `Caverns` | Jr-106 | `JUNO` |
| 232 | 082 | SYN LEAD | `Chorus Funk` | Jr-106 | `JUNO` |
| 233 | 082 | SYN LEAD | `Chunky Chorus` | Jr-106 | `JUNO` |
| 234 | 082 | SYN LEAD | `Contact Wah` | Jr-106 | `JUNO` |
| 235 | 082 | SYN LEAD | `Dark Ensemble` | Jr-106 | `JUNO` |
| 236 | 082 | SYN LEAD | `Duke Lead` | Jr-106 | `JUNO` |
| 237 | 082 | SYN LEAD | `Dust Storm` | Jr-106 | `JUNO` |
| 238 | 082 | SYN LEAD | `Effect Sound 1` | Jr-106 | `JUNO` |
| 239 | 082 | SYN LEAD | `Effect Sound 2` | Jr-106 | `JUNO` |
| 240 | 082 | SYN LEAD | `Effect Sound 3` | Jr-106 | `JUNO` |
| 241 | 082 | SYN LEAD | `Ethereal` | Jr-106 | `JUNO` |
| 242 | 082 | SYN LEAD | `Forbidden Plane` | Jr-106 | `JUNO` |
| 243 | 082 | SYN LEAD | `Froggy` | Jr-106 | `JUNO` |
| 244 | 082 | SYN LEAD | `Funk` | Jr-106 | `JUNO` |
| 245 | 082 | SYN LEAD | `Funky I` | Jr-106 | `JUNO` |
| 246 | 082 | SYN LEAD | `Funky II` | Jr-106 | `JUNO` |
| 247 | 082 | SYN LEAD | `Funky III` | Jr-106 | `JUNO` |
| 248 | 082 | SYN LEAD | `Funny Cat` | Jr-106 | `JUNO` |
| 249 | 082 | SYN LEAD | `FX Rise 2` | Jr-106 | `JUNO` |
| 250 | 082 | SYN LEAD | `Glassy Wah` | Jr-106 | `JUNO` |
| 251 | 082 | SYN LEAD | `Going Up` | Jr-106 | `JUNO` |
| 252 | 082 | SYN LEAD | `Hammer Lead` | Jr-106 | `JUNO` |
| 253 | 082 | SYN LEAD | `Hand Claps` | Jr-106 | `JUNO` |
| 254 | 082 | SYN LEAD | `Harmonica` | Jr-106 | `JUNO` |
| 255 | 082 | SYN LEAD | `Init` | Jr-106 | `JUNO` |
| 256 | 082 | SYN LEAD | `Lead I` | Jr-106 | `JUNO` |
| 257 | 082 | SYN LEAD | `Lead II` | Jr-106 | `JUNO` |
| 258 | 082 | SYN LEAD | `Lead III` | Jr-106 | `JUNO` |
| 259 | 082 | SYN LEAD | `Lunar Landers` | Jr-106 | `JUNO` |
| 260 | 082 | SYN LEAD | `Lute` | Jr-106 | `JUNO` |
| 261 | 082 | SYN LEAD | `Martian Chord` | Jr-106 | `JUNO` |
| 262 | 082 | SYN LEAD | `Melodic Taps` | Jr-106 | `JUNO` |
| 263 | 082 | SYN LEAD | `Mysterious Inve` | Jr-106 | `JUNO` |
| 264 | 082 | SYN LEAD | `Neg Lead` | Jr-106 | `JUNO` |
| 265 | 082 | SYN LEAD | `Owgan` | Jr-106 | `JUNO` |
| 266 | 082 | SYN LEAD | `Perc Sound 1` | Jr-106 | `JUNO` |
| 267 | 082 | SYN LEAD | `Perc Sound 2` | Jr-106 | `JUNO` |
| 268 | 082 | SYN LEAD | `Phase Combo` | Jr-106 | `JUNO` |
| 269 | 082 | SYN LEAD | `Phase Ensemble` | Jr-106 | `JUNO` |
| 270 | 082 | SYN LEAD | `Popcorn` | Jr-106 | `JUNO` |
| 271 | 082 | SYN LEAD | `PULSE LD` | Felucca/winampFM | `LOFI` |
| 272 | 082 | SYN LEAD | `PWM Chorus` | Jr-106 | `JUNO` |
| 273 | 082 | SYN LEAD | `RAVE` | Felucca/winampFM | `ANALOG` |
| 274 | 082 | SYN LEAD | `Recorder` | Jr-106 | `JUNO` |
| 275 | 082 | SYN LEAD | `Reed 1` | Jr-106 | `JUNO` |
| 276 | 082 | SYN LEAD | `Reed 2` | Jr-106 | `JUNO` |
| 277 | 082 | SYN LEAD | `Reed 3` | Jr-106 | `JUNO` |
| 278 | 082 | SYN LEAD | `Repeater` | Jr-106 | `JUNO` |
| 279 | 082 | SYN LEAD | `RESO` | Felucca/winampFM | `PHASE` |
| 280 | 082 | SYN LEAD | `Resonance Funk` | Jr-106 | `JUNO` |
| 281 | 082 | SYN LEAD | `Rocket Men` | Jr-106 | `JUNO` |
| 282 | 082 | SYN LEAD | `Rolling Wah` | Jr-106 | `JUNO` |
| 283 | 082 | SYN LEAD | `SAW EM UP` | DX7 (smk37_open) | `DX7` |
| 284 | 082 | SYN LEAD | `SAW EM UP2` | DX7 (smk37_open) | `DX7` |
| 285 | 082 | SYN LEAD | `SAW EM UP3` | DX7 (smk37_open) | `DX7` |
| 286 | 082 | SYN LEAD | `SAW LEAD` | Felucca/winampFM | `ANALOG` |
| 287 | 082 | SYN LEAD | `Shaker` | Jr-106 | `JUNO` |
| 288 | 082 | SYN LEAD | `SINE KEY` | Felucca/winampFM | `ANALOG` |
| 289 | 082 | SYN LEAD | `STEP LEAD` | Felucca/winampFM | `LOFI` |
| 290 | 082 | SYN LEAD | `Sustainer` | Jr-106 | `JUNO` |
| 291 | 082 | SYN LEAD | `SYN LEAD 1` | DX7 (smk37_open) | `DX7` |
| 292 | 082 | SYN LEAD | `SYN LEAD 2` | DX7 (smk37_open) | `DX7` |
| 293 | 082 | SYN LEAD | `SYN LEAD 3` | DX7 (smk37_open) | `DX7` |
| 294 | 082 | SYN LEAD | `SYN LEAD 4` | DX7 (smk37_open) | `DX7` |
| 295 | 082 | SYN LEAD | `SYN LEAD 5` | DX7 (smk37_open) | `DX7` |
| 296 | 082 | SYN LEAD | `SYNC LEAD` | Felucca/winampFM | `TRIO` |
| 297 | 082 | SYN LEAD | `The Surge` | Jr-106 | `JUNO` |
| 298 | 082 | SYN LEAD | `Thud Wah` | Jr-106 | `JUNO` |
| 299 | 082 | SYN LEAD | `Thunder` | Jr-106 | `JUNO` |
| 300 | 082 | SYN LEAD | `TIMBALI` | DX7 (smk37_open) | `DX7` |
| 301 | 082 | SYN LEAD | `TORIMTORA2` | DX7 (smk37_open) | `DX7` |
| 302 | 082 | SYN LEAD | `UFO` | Jr-106 | `JUNO` |
| 303 | 082 | SYN LEAD | `Vulcan Turbos` | Jr-106 | `JUNO` |
| 304 | 082 | SYN LEAD | `Wah Release` | Jr-106 | `JUNO` |
| 305 | 082 | SYN LEAD | `WIRE` | Felucca/winampFM | `PHASE` |
| 306 | 083 | SYN LEAD | `Calliope` | Jr-106 | `JUNO` |
| 307 | 089 | SYN PAD | `CLOUD PAD` | Felucca/winampFM | `GRAIN` |
| 308 | 089 | SYN PAD | `FROZEN` | Felucca/winampFM | `GRAIN` |
| 309 | 089 | SYN PAD | `SYN PAD 1` | DX7 (smk37_open) | `DX7` |
| 310 | 089 | SYN PAD | `SYN PAD 2` | DX7 (smk37_open) | `DX7` |
| 311 | 089 | SYN PAD | `SYN PAD 3` | DX7 (smk37_open) | `DX7` |
| 312 | 089 | SYN PAD | `SYN PAD 5` | DX7 (smk37_open) | `DX7` |
| 313 | 089 | SYN PAD | `SYN PAD 7` | DX7 (smk37_open) | `DX7` |
| 314 | 089 | SYN PAD | `SYN PAD 8` | DX7 (smk37_open) | `DX7` |
| 315 | 089 | SYN PAD | `Synth Pad` | Jr-106 | `JUNO` |
| 316 | 096 | SYN PAD | `FX Sweep` | Jr-106 | `JUNO` |
| 317 | 096 | SYN PAD | `FX Sweep 1` | Jr-106 | `JUNO` |
| 318 | 096 | SYN PAD | `Mellow Sweep` | Jr-106 | `JUNO` |
| 319 | 096 | SYN PAD | `Noise Sweep` | Jr-106 | `JUNO` |
| 320 | 096 | SYN PAD | `Noise Sweep 2` | Jr-106 | `JUNO` |
| 321 | 096 | SYN PAD | `Slow Sweep` | Jr-106 | `JUNO` |
| 322 | 096 | SYN PAD | `Space Sweep` | Jr-106 | `JUNO` |
| 323 | 096 | SYN PAD | `Sweep I` | Jr-106 | `JUNO` |
| 324 | 096 | SYN PAD | `Sweep II` | Jr-106 | `JUNO` |
| 325 | 096 | SYN PAD | `Sweet Sweep` | Jr-106 | `JUNO` |
| 326 | 100 | SYN FX | `SHIMMER` | Felucca/winampFM | `GRAIN` |
| 327 | 100 | SYN FX | `Space Sound 1` | Jr-106 | `JUNO` |
| 328 | 100 | SYN FX | `Space Sound 2` | Jr-106 | `JUNO` |
| 329 | 100 | SYN FX | `Space Sound 3` | Jr-106 | `JUNO` |
| 330 | 108 | ETHNIC | `Koto` | Jr-106 | `JUNO` |
| 331 | 112 | ETHNIC | `TIBET` | DX7 (smk37_open) | `DX7` |
| 332 | 115 | PERC/DRUMS | `STEEL DRUM` | DX7 (smk37_open) | `DX7` |
| 333 | 115 | PERC/DRUMS | `Steel Drums` | Jr-106 | `JUNO` |
| 334 | 116 | PERC/DRUMS | `BLOCK` | DX7 (smk37_open) | `DX7` |
| 335 | 118 | PERC/DRUMS | `COWBELL` | DX7 (smk37_open) | `DX7` |
| 336 | 118 | PERC/DRUMS | `HAND DRUM` | Felucca/winampFM | `PHYS` |
| 337 | 118 | PERC/DRUMS | `Tom Toms` | Jr-106 | `JUNO` |
| 338 | 122 | SFX | `Wind` | Jr-106 | `JUNO` |
| 339 | 122 | SFX | `WOODWIND 1` | DX7 (smk37_open) | `DX7` |
| 340 | 122 | SFX | `WOODWIND 5` | DX7 (smk37_open) | `DX7` |
| 341 | 122 | SFX | `WOODWIND 7` | DX7 (smk37_open) | `DX7` |
| 342 | 123 | SFX | `Surf's Up` | Jr-106 | `JUNO` |
| 343 | 128 | SFX | `DESCENT` | DX7 (smk37_open) | `DX7` |
| 344 | 128 | SFX | `WHAT IF` | DX7 (smk37_open) | `DX7` |
| 345 | 129 | PERC/DRUMS | `606 GM16` | Felucca/winampFM | `DRUM` |
| 346 | 129 | PERC/DRUMS | `606 KIT` | Felucca/winampFM | `DRUM` |
| 347 | 129 | PERC/DRUMS | `808 GM16` | Felucca/winampFM | `DRUM` |
| 348 | 129 | PERC/DRUMS | `808 KIT` | Felucca/winampFM | `DRUM` |
| 349 | 129 | PERC/DRUMS | `80S KIT` | Felucca/winampFM | `DRUM` |
| 350 | 129 | PERC/DRUMS | `909 GM16` | Felucca/winampFM | `DRUM` |
| 351 | 129 | PERC/DRUMS | `909 KIT` | Felucca/winampFM | `DRUM` |
| 352 | 129 | PERC/DRUMS | `ACOUSTIC KIT` | SAMPLE (Felucca/winampFM) | `SAMPLE` |
| 353 | 129 | PERC/DRUMS | `AFRO KIT` | Felucca/winampFM | `DRUM` |
| 354 | 129 | PERC/DRUMS | `AMBIENT KIT` | Felucca/winampFM | `DRUM` |
| 355 | 129 | PERC/DRUMS | `ARCADE KIT` | Felucca/winampFM | `DRUM` |
| 356 | 129 | PERC/DRUMS | `BOOM BAP` | Felucca/winampFM | `DRUM` |
| 357 | 129 | PERC/DRUMS | `BOOMBAP 16` | Felucca/winampFM | `DRUM` |
| 358 | 129 | PERC/DRUMS | `BRASIL 2` | Felucca/winampFM | `DRUM` |
| 359 | 129 | PERC/DRUMS | `BRASIL KIT` | Felucca/winampFM | `DRUM` |
| 360 | 129 | PERC/DRUMS | `CHIP KIT` | Felucca/winampFM | `DRUM` |
| 361 | 129 | PERC/DRUMS | `DEEP HOUSE` | Felucca/winampFM | `DRUM` |
| 362 | 129 | PERC/DRUMS | `DEEP KIT` | Felucca/winampFM | `DRUM` |
| 363 | 129 | PERC/DRUMS | `DEMBOW KIT` | Felucca/winampFM | `DRUM` |
| 364 | 129 | PERC/DRUMS | `DISCO KIT` | Felucca/winampFM | `DRUM` |
| 365 | 129 | PERC/DRUMS | `DR-55 KIT` | Felucca/winampFM | `DRUM` |
| 366 | 129 | PERC/DRUMS | `DRILL KIT` | Felucca/winampFM | `DRUM` |
| 367 | 129 | PERC/DRUMS | `DRUM KIT` | Felucca/winampFM | `DRUM` |
| 368 | 129 | PERC/DRUMS | `DUBSTEP KIT` | Felucca/winampFM | `DRUM` |
| 369 | 129 | PERC/DRUMS | `ELECTRO 16` | Felucca/winampFM | `DRUM` |
| 370 | 129 | PERC/DRUMS | `GARAGE KIT` | Felucca/winampFM | `DRUM` |
| 371 | 129 | PERC/DRUMS | `GLITCH KIT` | Felucca/winampFM | `DRUM` |
| 372 | 129 | PERC/DRUMS | `HOUSE KIT` | Felucca/winampFM | `DRUM` |
| 373 | 129 | PERC/DRUMS | `HYPER KIT` | Felucca/winampFM | `DRUM` |
| 374 | 129 | PERC/DRUMS | `INDUST KIT` | Felucca/winampFM | `DRUM` |
| 375 | 129 | PERC/DRUMS | `JAZZ KIT` | Felucca/winampFM | `DRUM` |
| 376 | 129 | PERC/DRUMS | `JUNGLE KIT` | Felucca/winampFM | `DRUM` |
| 377 | 129 | PERC/DRUMS | `LATIN 16` | Felucca/winampFM | `DRUM` |
| 378 | 129 | PERC/DRUMS | `LO-FI KIT` | Felucca/winampFM | `DRUM` |
| 379 | 129 | PERC/DRUMS | `MINIMAL KIT` | Felucca/winampFM | `DRUM` |
| 380 | 129 | PERC/DRUMS | `PERC KIT` | Felucca/winampFM | `DRUM` |
| 381 | 129 | PERC/DRUMS | `PHONK KIT` | Felucca/winampFM | `DRUM` |
| 382 | 129 | PERC/DRUMS | `RHYTHM 66` | Felucca/winampFM | `DRUM` |
| 383 | 129 | PERC/DRUMS | `SYNTHWV KIT` | Felucca/winampFM | `DRUM` |
| 384 | 129 | PERC/DRUMS | `TECHNO` | Felucca/winampFM | `DRUM` |
| 385 | 129 | PERC/DRUMS | `TECHNO 16` | Felucca/winampFM | `DRUM` |
| 386 | 129 | PERC/DRUMS | `TR-77 KIT` | Felucca/winampFM | `DRUM` |
| 387 | 129 | PERC/DRUMS | `TRAP KIT` | Felucca/winampFM | `DRUM` |
| 388 | 129 | PERC/DRUMS | `TRIBAL KIT` | Felucca/winampFM | `DRUM` |
| 389 | 129 | PERC/DRUMS | `VINTAGE KIT` | Felucca/winampFM | `DRUM` |
| 390–421 | 130 | USER | `U01`–`U32` | User Flash | `Any` |
