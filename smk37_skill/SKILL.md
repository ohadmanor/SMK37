---
name: smk37-elite-firmware-builder
description: Build, package, install and recover custom firmware for the M-Vave SMK-37 Elite (and SMK-37 Pro / MKE-P37 / Starrykey 37 Play), the 37-key MIDI keyboard on the JieLi AC791N chip shared with the M-Vave FM-1. Covers writing a new original firmware (Vector37/Makkuro37/fm1-base skeletons, pads, faders, wheels, RGB pads, screen, audio engine, flash storage), setting up the JieLi pi32v2 toolchain in WSL2, building MODEL=elite/pro/mke .fwsc packages, checking packages, full flash backups (M-Flasher, jl-uboot-tool, UBOOT), installing, returning to stock with M-UPGRADE, and fixing problems (keys read "C", black screen, stuck update mode). Use this skill whenever the user mentions SMK-37 / SMK37 / Elite / MKE-P37 / M-Vave keyboard firmware, .fwsc files, genkigenki.github.io/smk37, Felucca / SLOOP / Snoop37 / Vector37 / Makkuro37 / Erik37 / BB-37 on the SMK, or wants to make, flash, back up or rescue firmware for this keyboard, even if they don't say "firmware builder".
---

# SMK37 Elite firmware builder

The SMK-37 (Pro, **Elite**, MKE-P37, Starrykey 37 Play — one hardware under four names) runs the same JieLi AC791N
chip, boot chain and update loader as the M-Vave FM-1. A community scene (hub: https://genkigenki.github.io/smk37/)
writes original firmwares for it and ports FM-1 firmwares to it with a thin board layer. This skill holds that
knowledge, distilled from the hub, the fm1-to-smk37 port kit, the originals, the community firmwares and the recovery
tools (snapshot 2026-11-28). The repos move fast: when a detail decides something (a branch, a flag, a version),
check the live repo and trust it over this snapshot.

## How to work with the owner

You write code, build, read logs and explain. **The owner does every hardware action**: plugging, installing,
backups, opening MIDI/serial ports. Prepare the exact package, command and expected outcome; then wait for what
they report. They decide design questions (ask a few at a time and record answers in a plan file); you don't guess
the panel. Git: work on a branch; the owner merges, pushes, tags and publishes.

## Safety rules (they protect parts of the unit that can't be replaced)

1. **Protected flash, never written by firmware or tools you produce:** `0x00000-0x03FFF` (boot), `0xC0000-0xC1FFF`
   (Bluetooth pairing + factory key/pad/wheel calibration, `trimdat` at 0xC1224), `0xF4000-0xFDFFF` (stock
   resources, needed to go back to stock), `0xFF000-0xFFFFF` (chip key, MAC). Calibration is unique per unit and
   can't be downloaded again. Keep the board layer's allow-list, `_Static_assert`s and RAM-driver guard; never
   widen them to make something fit — move the data instead.
2. **Backup before the first install**, verified (`scripts/verify_dump.py`). Never suggest skipping it.
3. **Never let an FM-1 package near an SMK-37** (an FM-1 layout erases calibration and the USR area) and give an
   Elite the Elite package. Check every package with `scripts/fwsc_check.py --expect-model "SMK-37 Elite"` before
   handing it over.
4. **Pins:** never drive PB1 (charger/8 s reset); PH8, PA9, PH6, PH9 are matrix rows (never outputs; no TRS MIDI IN
   on PH8 — keep `FELUCCA_UART 0`); PC9 stays analog.
5. **Keep the way back:** each package carries its model's identity so M-UPGRADE accepts the factory firmware;
   keep OCTAVE- + OCTAVE+ (5 s) → update mode/UBOOT and the soft key `F0 22 24 35 7D F7` working.
6. **No vendor material in repos:** no stock firmware, dumps, disassembly, SDK files; no personal paths, serials or
   e-mail addresses in published docs, logs or commits.

## Elite quick facts

| | SMK-37 Elite |
|---|---|
| Hardware vs Pro | identical; `MODEL=elite` changes only identity strings and the package stem |
| Stock identity / file | `SMK-37 Elite_016`; `SMK-37 Elite_016.fwsc` (705,236 B, 20 blocks, sha256 `b2ee38ab…99cb6`) from m-vave.com |
| Custom identities (Felucca family) | app `SMK-37 Elite_900` / release `_9XY`; loader `ota-SMK-37 Elite_900`; recovery `SMK-37 Elite_000`; update record `ota-SMK-37 Elite_016` (20 B) |
| Flash part | 0x856014 seen on an Elite (0xEB6014 on a Pro) — allow-list both |
| Panel | 37 velocity keys, 16 RGB velocity pads, 8 encoders, 4 faders, pitch + mod wheel, 18 buttons, 240x240 screen, pedal jack, TRS MIDI **OUT**, USB-C |

## What does the user want? (route)

| Request | Do this | Read |
|---|---|---|
| A new firmware of their own ("make a drum machine / synth / game for my Elite") | Workflow A | `references/new-firmware.md`, `references/controls-and-ux.md`, `assets/firmware-plan.yaml` |
| Build an existing SMK firmware (or theirs) for the Elite, set up the toolchain, CI, make packages | Workflow B | `references/toolchain-and-build.md` |
| Install, back up, go back to stock, fix a problem | Workflow C | `references/install-and-recovery.md` |
| Check / explain a `.fwsc` file, identities, protocol, installer rules | run `scripts/fwsc_check.py` | `references/packages-and-identity.md` |
| Hardware facts (pins, matrix, pads, ADC, LEDs, flash map, display) | — | `references/hardware.md` |
| "What firmwares exist / which should I install / which to fork" | — | `references/firmware-catalog.md` |
| Port an FM-1 firmware to the SMK | clone github.com/genkigenki/fm1-to-smk37 and follow its `AGENTS.md` step by step (questions first, FM-1 build byte-identical, all models, upstream PR); this skill's references still apply for hardware, packages and recovery | kit `AGENTS.md`, `docs/03`, `docs/06`, `docs/08` |

## Workflow A — a new original firmware

1. **Plan with the owner.** Copy `assets/firmware-plan.yaml` into the new repo; fill it from their answers (concept,
   sound, pads/faders/wheels/knobs/buttons using the patterns in `controls-and-ux.md`, screen, storage, extras, name,
   licence, data family, identity number, USB name). Show it, get an OK.
2. **Pick the skeleton** (`new-firmware.md` §1). Default: fork **Vector37** (GPL-3.0; the most complete SMK
   feature set, simulator, golden screens). fm1-base + felucca-bsp (MPL-2.0, clean `plat.h`, erik37-style) when
   licence freedom or a clean API matters.
3. **Environment + baseline:** inside WSL, `sh scripts/setup_wsl_toolchain.sh --check`; clone with
   `-c core.autocrlf=false`; build the skeleton unchanged with `MODEL=elite sh build.sh`; run the tests. Green
   baseline first.
4. **Rename and re-identify** (checklist `new-firmware.md` §3): unity file, brand, unique data family (≤ 7 chars),
   USB name containing "SMK", own identity number (≤ 20 chars with "SMK-37 Elite_").
5. **Build features in small host-tested steps:** engine → WAV, screens → PNG, then controls, storage, settings.
   Respect the build checks (MMIO only in `hal/`, slot 0x97400, RAM ≤ 96 KiB, pool spare ≥ 8 KiB, no double, no
   ROM refs) and the runtime model (10 kHz input tick, 5.8 ms audio halves, ~60 Hz main loop).
6. **All models:** `sh scripts/build_all_models.sh --tests` (Elite first, then Pro, MKE; packages checked).
7. **Device loop:** owner backs up (first time), installs, plays, reports; you fix. Log results in `device_tests`.
8. **Docs and release:** README from `assets/README-template.md`, per-model packages + SHA256SUMS, licences and
   credits, honest "tested on" line.

## Workflow B — build and package

1. Make sure WSL2 exists (`wsl -l -v` on Windows; if not, the owner runs `wsl --install -d Ubuntu-24.04` as admin
   and reboots). All builds run inside WSL, in `~/src`, never in Git Bash.
2. `sh scripts/setup_wsl_toolchain.sh` (installs JieLi toolchain → `~/.jieli/toolchain`, AC79 SDK tool files →
   `~/fw-AC79_AIoT_SDK`, venv with Pillow+raqm; `--check` to only report).
3. Identify the repo's layout and use its build (`toolchain-and-build.md` §4): `MODEL=elite sh build.sh`,
   `BOARD=smk37 MODEL=elite sh build.sh` (SLOOP/Felucca-layer), `./build.sh` (fm1-base), BB-37's `board/build.py`.
4. `sh scripts/build_all_models.sh` for the three models (copies each package out immediately — models share
   `build/` intermediates), then hand over packages with SHA-256 and the `fwsc_check.py` verdict.
5. **Keep `devops/build_fwsc.bat` in sync:** Every time a new feature, code generator, asset, sound table, or build flag is added, update `devops/build_fwsc.bat` so the Windows build script stays up to date and reproduces the complete firmware build and `fwsc_check.py` verification cleanly.
6. For repos with an FM-1 target that must stay upstream-identical: hash before, `sha256sum -c` after, FM-1 built
   last before tests (`__DATE__` makes day-to-day builds differ).

## Workflow C — install, backup, recovery (triage)

Start by asking what they see and what they did last; then walk `install-and-recovery.md` §4. The most common:

| They say | Answer |
|---|---|
| "How do I install X on my Elite?" | V016 first, backup, then the hub's / author's web installer (Chrome or Edge) with the **Elite** package |
| Stuck at "switching to update mode" (Windows) | browser bug: kill Chrome/Edge in Task Manager, reopen, Connect, Install again; prevent with `chrome://flags/#use-winrt-midi-api` = Enabled |
| New firmware dark / restarting | hold OCTAVE- + OCTAVE+ 5 s → update mode → install again or go back to stock |
| Every key reads "C" on stock | the hub's Repair (~10 min, keeps calibration), then M-Vave's wheel calibration if wheels are dead |
| PC shows "WL82 UBOOT1.00" disk | mask-ROM download mode, not bricked; never use FM-1 factory files; M-Flasher can restore/install |
| Back to stock | M-UPGRADE with the Elite V016 `.fwsc`; or the hub's drop zone / M-Flasher if M-UPGRADE refuses |
| Backup | M-Flasher `backup` (easiest) or jl-uboot-tool Method A; verify both dumps with `scripts/verify_dump.py` |

## Bundled scripts

| Script | Where it runs | What |
|---|---|---|
| `scripts/fwsc_check.py PKG… [--expect-model "SMK-37 Elite"] [--json]` | any Python 3.8+ (no deps) | identity, model, version family, block count, CRCs, board layout from the region table, known stock hashes; exit 0 OK / 1 WARN / 2 FAIL |
| `scripts/verify_dump.py d1.bin d2.bin` | any Python | 1 MiB, identical, `trimdat` at 0xC1224, curves strictly rising, unit-unique ranges present; exit 0/1/2 |
| `scripts/setup_wsl_toolchain.sh [--check] [--no-apt]` | WSL2 / Linux x86-64 | toolchain, SDK files (hash-checked), venv with Pillow+raqm, prints env exports |
| `scripts/build_all_models.sh [--release X.Y] [--fm1-last] [--tests]` | WSL at a repo root | Elite → Pro → MKE builds, packages copied to `dist/`, SHA256SUMS, each package checked |

Run the Python scripts with `python -I` when they read files the owner downloaded. They never talk to a device.

## Reference map

- `references/new-firmware.md` — skeletons, workflow, rename checklist, runtime model, input/LED/MIDI API, screen,
  engine and CPU budget, storage rules, console, tests, release and licences, FM-1 too, Elite notes.
- `references/controls-and-ux.md` — panel IDs, reserved combos, mapping patterns with where they were used, UX rules.
- `references/toolchain-and-build.md` — WSL2, toolchain, SDK, cloning, build commands per skeleton, build checks,
  tests/simulators, CI template, troubleshooting.
- `references/packages-and-identity.md` — identities per model, version families, `.fwsc` format, update protocol,
  installer rules, data families.
- `references/install-and-recovery.md` — pre-install checklist, backups, installers, troubleshooting, return to
  stock, the "C" repair, UBOOT/dongles, m-bootloader, M-Flasher, Windows specifics.
- `references/hardware.md` — the datasheet: models, flash map, calibration record, display, pad LEDs, key matrix,
  buttons, encoders, ADC muxes, faders, wheels, power, MIDI, USB.
- `references/firmware-catalog.md` — every firmware on the hub with repos, licences, Elite packages, stock links,
  mods, community.
- `references/drysynth37-architecture.md` — DrySynth37 unified multi-engine architecture, zero-FX/zero-seq slimming,
  Organvave/DX7/GM table integration, dual-mode pads (`KNOB BANK` / `PAD BANK`), ISR sustain pedal, universal mod wheel,
  and the `gfx.c` 124 px canvas band-splitting rule.

Sources to clone when you need the real thing: github.com/genkigenki/fm1-to-smk37 (kit, CC BY-NC 4.0),
github.com/genkigenki/Vector37 · Makkuro37 · Speak37 · erik37, github.com/genkigenki/sloop-fm1 (`smk37`,
`snoop37-2.8.5`), github.com/charlesvestal/fm1-base, github.com/TexasRADIO/smk37-elite-firmware,
github.com/MiloMeowzers/sloop-smk37, github.com/genkigenki/smk37-repair, github.com/jvitkauskas/m-flasher ·
m-bootloader, github.com/kagaimiq/jl-uboot-tool.
