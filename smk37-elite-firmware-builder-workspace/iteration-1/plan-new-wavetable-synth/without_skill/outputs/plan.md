# Plan: your own 4-voice wavetable firmware for the M-VAVE SMK-37 Elite

Target: 4 voices, 16 pads pick the wavetable, 4 faders set A/D/S/R, the mod wheel scans through the table's frames, presets saved in flash.
Host: Windows 11, no WSL yet, first firmware build.
Status: plan only. No code is written yet and nothing has been sent to a keyboard.

---

## 0. Summary

| Question | Answer |
|---|---|
| Codebase to start from | **Vector37** (github.com/genkigenki/Vector37, GPL-3.0). It already has wavetable oscillators (banks of 32 frames, two frames crossfaded per voice), the SMK-37 board layer, an `elite` build target, a guarded flash map and an installer. |
| Build environment | WSL2 (Ubuntu) + JieLi's Linux pi32v2 toolchain + JieLi AC79 SDK `AC79NN_SDK_V1.2.1_2023-12-13`. The toolchain is Linux x86-64 only, so it can't run natively on Windows. |
| Exact build command | In the Ubuntu shell, at the repo root: `MODEL=elite sh build.sh` produces `build/vector37-elite.fwsc` (after renaming: `build/<yourname>-elite.fwsc`) with identity **`SMK-37 Elite_700`**. |
| Make it yours | Rename the source unit, data-family tag, USB names, splash, version and installer port filter. Keep the `SMK-37 Elite_` identity prefix, the `_7XY` numbering and the update loader. See §4. |
| Presets go in | The store window **0x9D000–0xBAFFF**, as A/B sector pairs with CRC. Your bank goes at 0x9F000/0xA0000, and the owner tag stays at 0xAF000. See §6. |
| Never touch | 0x00000–0x03FFF (boot), 0xC0000–0xC1FFF (Bluetooth pairing + **factory calibration**), 0xF4000–0xFDFFF (stock resources), 0xFF000–0xFFFFF (key_mac). Also never use 0xBB000–0xBFFFF (update staging) for data. |
| Safe install | Get on stock Elite V016, then take a full verified flash backup. Do a round trip with an unmodified build and back to stock. Only then install your build, from Windows with `py tools\fm1_install.py`, checking the identity before and after. See §7. |

---

## 1. What was verified for this plan, and what wasn't

Verified (read from the actual files, 2026-11-28):
- **Elite stock flash map.** I decoded M-VAVE's official `SMK-37 Elite_016.fwsc` (SHA-256 `b2ee38abfef3ae922e4eecdb8a551e14345300ae6f270265feacd33b6ef99cb6`, 705,236 bytes). Its download URL serves the same bytes as the copy in M-VAVE's dev kit. Its region table is identical to the Pro V016's (table in §6). The Elite package carries identity `SMK-37 Elite_016` in **20** marker blocks, while the Pro's uses 36.
- **Vector37 at commit `08742a4` (2026-10-23).**
  - `tools/build.py` supports `--model elite` / `MODEL=elite`. This sets the identity `SMK-37 Elite_700`, `-DSMK_MODEL="SMK-37 Elite"` and the update record `ota-SMK-37 Elite_016`.
  - `firmware/hal/fm1_flash_map.h` has an explicit allow-list with `_Static_assert`s and a second runtime guard (`FL_GUARD`) in the RAM flash driver.
  - `firmware/src/storage.c` writes A/B sectors with CRC-32 and commits the header last.
- **Installer behaviour.** Vector37's installer treats Pro, Elite and MKE-P37 as the same keyboard (`same_keyboard()` in `tools/fm1_install.py`), so it **will** install a Pro build on an Elite. Skiff's installer checks the exact model and has a `--uboot` backup mode that writes nothing to the app area.
- **SDK tag.** `AC79NN_SDK_V1.2.1_2023-12-13` exists on Gitee. There is no GitHub mirror.

Not verified:
- Nothing was run on hardware. No keyboard was connected.
- **No public source confirms any community firmware running on an Elite.** Skiff says its Elite package has not been tried on a keyboard. Vector37 states no Elite test status. The hardware is documented as identical across Pro, Elite and MKE-P37, and the flash maps match, but treat yourself as an early Elite tester. That is why §7 starts with a backup and a round trip to stock.
- The `trimdat` calibration marker at 0xC1224 was observed on a Pro unit. On your Elite, confirm it from your own dump.

---

## 2. Which codebase, and why

| Candidate | Fit for "simple 4-voice wavetable synth" | Elite | Windows build | Verdict |
|---|---|---|---|---|
| **Vector37** (genkigenki, GPL-3.0) | Best. Wavetable engine with banks × 32 frames and per-voice two-frame crossfade (`engine.c: wt_load/wt_pos`). 16 pads, 4 faders and the mod wheel are already wired. 16-slot user preset bank in flash. About 10k lines in `firmware/src` + `firmware/hal`. | `MODEL=elite` gives `vector37-elite.fwsc`. No hardware confirmation. | WSL2 | **Start here.** |
| M-VAVE **SMK37 OPEN V01** dev kit (official, open.m-vave.com) | Poor. The audio engine is a closed binary (`sdk/synth.json: "sealed_audio_api": true`). The hash-locked `sdk/Build.ps1` refuses to link unless the whole 8-track groovebox stays in. Your synth would be a layer bolted onto their groovebox, and its projects and samples already fill the user partition. | Official, `-Model elite` | **Native Windows** (JieLi 2.5.3 toolchain in `C:\JL\pi32`) | Use it only if you want to extend M-VAVE's groovebox, not to replace it. |
| **Skiff** (illuminus5, GPL-3.0) | Groovebox with 14 engines and a sequencer: far more to strip out. It has the best-documented SMK flash layout and installer. | `BOARD=smk37 MODEL=elite`. Elite package not tried on a keyboard. | WSL / Linux / Docker | Use only its **installer's `--uboot` mode** for the backup (§7). |
| Makkuro37 / SLOOP `smk37` (genkigenki / isod89) | Drone synth / looper. Same board layer as Vector37, but no wavetables. | Builds for Elite | WSL | Good reading material for the board layer. |

Why Vector37 wins:
- It is the smallest step from what exists to your spec. Its generators already read a frame position in `frames × 65536` and load the two neighbouring frames into SRAM, so "mod wheel scans the table" is a remap, not new DSP.
- Its storage and flash guard are already shaped the way the SMK needs.
- The Elite identity is handled in one place, the build flag, so the stock M-VAVE updater still accepts your keyboard for a return to factory firmware.

Pin the commit: `git checkout 08742a4198f99e2db2846b00b70ed6808239c447`. Fork it under your own name before changing anything.

Notes if you ever use the official kit:
- `.\build.bat elite` alone links and checks but **does not produce a .fwsc**.
- For a local package, use `.\sdk\Build.ps1 -Model elite -FirmwareOnly -Toolchain 'C:\JL\pi32'`. That produces `build\elite\generated\SMK37_ELITE_OPEN.fwsc`.
- Its layout is different. It moves Bluetooth pairing to 0x7B000, and its user partition spans 0x7C000–0xFEFFF, which **physically includes the stock calibration sector 0xC1000**. If your Elite ever ran SMK37 OPEN, restore Elite V016 with its workbench before anything else, and check your dump for `trimdat` (§7.2).

---

## 3. Build environment on Windows 11

### 3.1 One-time setup on the Windows side
1. Install WSL2 with Ubuntu: open PowerShell **as Administrator**, run `wsl --install -d Ubuntu-24.04`, then reboot. Open "Ubuntu" from the Start menu and create your Linux user.
2. Install Windows Python 3.12 packages for the installer. WSL2 cannot see USB MIDI devices, so installing always happens on the Windows side:
   ```powershell
   py -m pip install mido python-rtmidi                    # installers (Vector37 / Skiff)
   py -m pip install crcmod pyyaml pycryptodomex tqdm      # jl-uboot-tool (backup)
   ```
3. Use Chrome or Edge only if you prefer the web installers. The Python path below is the one that installs your own local build.

### 3.2 Inside Ubuntu (WSL)
Always build in the Ubuntu terminal. Don't build from Git Bash, which drops `$` variables (port-guide pitfall). Keep the tree in the Linux filesystem (`~/src`), not under `/mnt/c`.
```sh
sudo apt update
sudo apt install -y git curl xz-utils python3 python3-pil libraqm0 build-essential
python3 -c "from PIL import features; print('raqm', features.check('raqm'))"   # should print True (font generator)

git config --global core.autocrlf false          # CRLF breaks patches and hashes
mkdir -p ~/src && cd ~/src
git clone -c core.autocrlf=false https://github.com/<you>/wave4.git   # your fork of Vector37 ("wave4" is a placeholder name)
cd wave4 && git config --local core.autocrlf      # must print: false

sh tools/get_toolchain.sh                         # JieLi Linux toolchain -> ~/.jieli/toolchain (pi32v2 clang 4.0.1)
git clone --depth 1 --branch AC79NN_SDK_V1.2.1_2023-12-13 \
    https://gitee.com/Jieli-Tech/fw-AC79_AIoT_SDK.git ~/fw-AC79_AIoT_SDK
```
- `build.sh` finds both at their default paths: `JIELI_TOOLCHAIN=~/.jieli/toolchain` and `AC79_SDK=~/fw-AC79_AIoT_SDK`.
- The build uses three files from the SDK: `cpu/wl82/tools/uboot.boot`, `cfg_tool.bin` and `cfg/eq_cfg_hw.bin`. It checks them against SHA-256 values in `tools/build.py`.
- **If the build prints `warning: SDK … differs from AC79NN_SDK_V1.2.1`, stop and fix the SDK checkout. Never flash that package.**

---

## 4. The exact build command for your Elite

```sh
cd ~/src/wave4
MODEL=elite sh build.sh                    # development build
# release build: identity SMK-37 Elite_7XY, file build/<stem>-elite-X.Y.fwsc
MODEL=elite sh build.sh --release 0.1      # -> identity SMK-37 Elite_701
sh tests/run_tests.sh /tmp/wave4-tests     # host tests (flash guard, storage, owner tag, OTA, recovery)
```
Before you take the file anywhere, read the last line of the build output:
```
package  /home/<you>/src/wave4/build/vector37-elite.fwsc  NNNNNN B, identity SMK-37 Elite_700, board smk37
```
- The identity **must say `SMK-37 Elite_…`**. If it says `SMK-37 Pro_…`, you forgot `MODEL=elite`, so don't install it.
- Every line before it must be `ok`. Any `FAIL` aborts the build.

Copy the package to Windows: `cp build/*-elite*.fwsc /mnt/c/smk37/` (create `C:\smk37` first). Also copy `tools/fm1_install.py` there.

---

## 5. Make it your own: rename and change list

The paths below are in Vector37 `08742a4`. Do the renames as one commit before touching any DSP, build, run the tests, and install the result once (§7.4). That isolates renaming problems from synth problems.

| What | Where | Change to | Why it matters |
|---|---|---|---|
| Source unit | `firmware/src/vector37.c`. It `#include`s every other `.c` file. | `firmware/src/wave4.c` | Your project. |
| Build references | `tools/build.py`: `stem = "vector37"` (≈l.338), plus `vector37.c/.o/.elf/.dis/.bin` (≈l.187–234 and l.376) | `wave4` | Output becomes `build/wave4-elite.fwsc`. |
| Version | `#define MK_VERSION "0.3.2"` (vector37.c l.9) | `"0.1.0"` | Shown on the console and screen. |
| **Data family / owner tag** | `#define FELUCCA_DATA_FAMILY "VECTOR"` (vector37.c l.125). Keep `FELUCCA_DATA_UNTAGGED_OK 0`. | 1–7 letters, e.g. `"WAVE4"`. The tag at 0xAF000 becomes `SMK37DATAWAVE4`. | Stops Vector37 (or any other firmware) from reading your presets as its own data, and the reverse. Compare all 16 bytes; with 7 letters there is no terminating NUL. Update `tests/owner_test.c`. |
| USB names | `firmware/src/usb.c` l.271–279. `STR1` = manufacturer "Hügelton Instruments". `STR2` = "Vector37" (MIDI port) and "Vector37 Update" (`FELUCCA_LOADER`, the update loader). | Your names. The first byte of each descriptor = 2 + 2 × number of characters. | This is the MIDI port name Windows shows. |
| **Installer port filter** | `tools/fm1_install.py` l.45 `PORT_RE = re.compile(r"fm-1\|smk\|elite\|…\|vector\|…")` | Add `wave4` **in the same commit** as the USB rename. | The installer only probes ports matching this regex. If your new loader name isn't in it, an install can stall after the restart into the loader. That is recoverable, but frightening. |
| Splash / console | `firmware/src/draw.c` ≈l.2496 `"VECTOR37"`; `firmware/src/console.c` l.190, l.497 | Your name | Cosmetic. |
| Docs / headers | `README.md`, `build.sh` comments, `docs/`, `web/sim` titles | Yours | Delete `ref/` (the Beetlecrab Vector manual, CC BY-SA). It isn't firmware and isn't yours. |
| Copyright | SPDX/copyright headers | **Keep** the existing lines (Leo Kuroshita / Hügelton; M. Geisler) and **add** yours, with a "modified by … (date)" note | Required by GPL-3.0 §5. |

Do **not** change:
- **The `SMK-37 Elite_` identity prefix and the update-record name** (`ota-SMK-37 Elite_016`, from `SMK_MODEL` in `ota.c`). M-VAVE's updater and every installer identify the model by this string. It is also your way back to factory firmware. Never invent a prefix like `WAVE4_100`.
- **The `_7XY` number scheme** (`PRODUCT`/`BOARD_PREFIX` in `build.py`). The installer recognises its own interrupted loaders by `ota-…_[79]\d\d` and resumes them.
- **`firmware/loader/*`, `tools/fm1pkg_make.py`, the protected ranges in `firmware/hal/fm1_flash_map.h`, `bootguard.h` / `recovery.c` / `ota.c`.** These are the parts that make an install, a resume and a rescue work.
- **USB VID:PID 1209:0001 / 0002 (pid.codes test IDs).** These are fine for private use. Before publishing binaries, request your own PID from pid.codes.

Remove later, while building the synth: `orbit.c`, the planet drawing in `draw.c`, factory scenes in `scenes.c`/`presets.c`. Keep `hal/`, `usb.c`, `audio.c`, `mix.c`, `analog.c`, `lcd.c`/`gfx.c`, `storage.c`, `ota.c`, `recovery.c`.

### 5.1 Where your spec lands in the code (orientation, not a design)

| Spec | Starting point in Vector37 | Notes |
|---|---|---|
| 4 voices | `synth.h: #define NVOICE 8` | Set to 4. Use oldest-note stealing. |
| Pads 1–16 pick the wavetable | `ui.c` pad handling (currently 4 planets × 2×2) and `PAT_W1..W8` banks in `synth.h` | Go from 8 banks to 16. Light the selected pad's LED. |
| Faders = A/D/S/R | `ui.c`/`params.c`. The faders currently set family/size/speed/morph. Raw full scale is 1023. | Add a per-voice ADSR in `engine.c`. After loading a preset, use pick-up (soft takeover) so the physical fader positions don't jump. |
| Mod wheel scans | `wt_pos()` / `v->wpos` (frames × 65536). The wheel is currently MOON SPEED. | Raw range is roughly 474–629, and up gives a lower value. Keep `analog.c`'s runtime self-calibration. Smooth per block to avoid zipper noise. |
| Wavetable data | `WT_DATA`, built into the app area (LZ4 blocks, mip levels `WT_LVL`) | Budget: 16 tables × 32 frames × 256 samples × 2 B = 256 KiB raw, before LZ4. The app area is 0x4000–0x9CFFF (~612 KiB, code included). Read the `app … B` line the build prints. |

Rules that keep it stable:
- **No flash reads or writes from the audio interrupt.** Flash is unavailable while a sector is being written, so copy the frames into SRAM first, as `wt_load()` does.
- Write presets only on an explicit SAVE, never on every fader move.

---

## 6. Flash: where presets go and what you must never touch

### 6.1 Elite flash map (1 MiB; region table decoded from the official Elite V016)

| Range | Stock region | Rule for your firmware |
|---|---|---|
| 0x00000–0x03FFF | Header, SPL (`uboot.boot`), `isd_config` | **NEVER write.** |
| 0x04000–0x9CFFF | App area (PRCT) | Written only by the update loader during an install. |
| 0x9D000–0xBAFFF | VM: **your store window** (`FL_DATA`) | Presets and settings. |
| — 0xB0000 | Stock firmware's VM data | Avoid. |
| 0xBB000–0xBFFFF | VM: update staging + update record (`FL_OTA`) | Installer/loader only. **Never put presets here.** |
| 0xC0000–0xC0FFF | BTIF: Bluetooth pairing | **NEVER write.** Unit-specific. |
| 0xC1000–0xC1FFF | USRTRIM: **factory key/pad/wheel calibration** (`trimdat`) | **NEVER write.** Unit-specific and cannot be recreated. |
| 0xC2000–0xE9FFF | USRFLASH (`FL_SMP`, 160 KiB) | Allowed for bulk data, e.g. user-loaded wavetables later. |
| 0xEA000–0xF3FFF | USRFLASH tail + unlisted | Don't use. |
| 0xF4000–0xFDFFF | USR: stock resources (37,382-byte image) | **NEVER write.** Needed to return to stock. |
| 0xFE000–0xFEFFF | Unlisted | Don't use. |
| 0xFF000–0xFFFFF | key_mac: chip key + MAC | **NEVER write.** Unit-specific. |

### 6.2 Your preset layout, using Vector37's `storage.c` unchanged

- Objects are A/B sector pairs: `0x9D000 + (obj*2 + copy) * 0x1000`.
- A save erases the copy that is *not* current, writes the payload at +256, then writes the 32-byte header (magic, seq, len, CRC, header CRC) last. On load, the valid copy with the highest `seq` wins. A power cut mid-save therefore leaves the previous preset in charge.
- Payload limit: 3,840 bytes per object.
- Plan:
  - `OBJ_SETTINGS` at 0x9D000/0x9E000.
  - `OBJ_SCENE0`, renamed to `OBJ_PRESETS`, at 0x9F000/0xA0000. 16 presets × ~24 B fits in one object: `{version, table 0–15, A, D, S, R, scan default, level, name[12]}`.
  - Objects 2–8 (0xA1000–0xAEFFF) are room for more banks.
- **Keep `OBJ_COUNT` at 9.** `_Static_assert(ST_OWNER_OFF == 0xAF000u)` pins the owner tag at 0xAF000, which every SMK port shares.
- Version your preset struct with a `version` byte and migrate on load.
- If you add a new window, add it to `fm1_flash_map.h` with its own `_Static_assert(FL_WIN_SAFE(lo, hi))`. Never bypass `FL_GUARD`.
- Test: a host test in `tests/storage_test.c` that cuts a save at every step. On hardware, unplug USB during a save and check the old preset still loads.

Consequence to accept: installing your firmware clears any other firmware's data in the store (different owner tag), and the reverse is also true. Factory calibration is not in the store and is never touched.

---

## 7. Getting it onto the keyboard safely

Ground rules:
- Use a direct USB port on a laptop running on mains power, with sleep disabled. Don't use a hub.
- Close every DAW or MIDI app first, because Windows lets only one app open the MIDI port.
- Never unplug during a write.
- **Never install an FM-1 package on the SMK.** It erases the calibration and overwrites the stock resources.
- **Never install a `-pro` or `-mke` build on your Elite.** Vector37's installer won't stop you.
- Never install one custom firmware directly over another. Go through stock V016 in between.

### 7.1 Prerequisites
1. Check the label on the bottom: **SMK-37 Elite**.
2. Run `py C:\smk37\fm1_install.py --info`. It only queries the identity and writes nothing. Expect `SMK-37 Elite_016`.
   - On older firmware (V013/V015), first update with M-VAVE's own updater (M-UPGRADE, m-vave.com/download). The first custom install requires V016.
   - If it reports `SMK-37 Pro_…` on Elite hardware, an earlier custom build changed the identity. Restore Elite V016 first.
3. Download the official Elite V016 and check its hash:
   ```powershell
   curl.exe -L -o "C:\smk37\SMK-37 Elite_016.fwsc" "https://yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Elite/SMK-37%20Elite_016.fwsc"
   (Get-FileHash "C:\smk37\SMK-37 Elite_016.fwsc").Hash   # must be B2EE38ABFEF3AE922E4EECDB8A551E14345300AE6F270265FEACD33B6EF99CB6
   ```

### 7.2 Full flash backup (strongly recommended before the first install)
This is the only copy of your unit's calibration and Bluetooth/MAC data.
1. Download from the Skiff 2.7.2 release: `skiff-2.7.2-smk37-elite.fwsc`, and `tools/fm1_install.py` from the same tag. Save the installer as `C:\smk37\skiff_install.py`.
2. Run `py C:\smk37\skiff_install.py --uboot C:\smk37\skiff-2.7.2-smk37-elite.fwsc` and answer `y`.
   - The stock app starts Skiff's loader in its staging area. **The app area is not written.**
   - The loader then sends the UBOOT key, and the keyboard reappears as the USB disk **"WL82 UBOOT1.00"**.
   - **If Windows offers to format the disk: Cancel. Never format it.**
3. In an **elevated** PowerShell (raw SCSI access needs admin):
   ```powershell
   git clone https://github.com/kagaimiq/jl-uboot-tool C:\smk37\jl-uboot-tool
   mkdir C:\smk37\backup
   cd C:\smk37\jl-uboot-tool
   py jldevfind.py                                            # lists the UBOOT device
   py jluboottool.py --chip wl82 "read 0 0x100000 C:\smk37\backup\elite-A.bin"
   py jluboottool.py --chip wl82 "read 0 0x100000 C:\smk37\backup\elite-B.bin"
   # wl82 = AC791N, which the tool's chips.yaml lists. If auto-detect fails, add --device \\.\PhysicalDriveN (N from Disk Management)
   ```
4. Verify:
   - Both files are exactly 1,048,576 bytes.
   - `Get-FileHash` gives identical SHA-256 values.
   - `py -c "d=open(r'C:\smk37\backup\elite-A.bin','rb').read(); print(hex(d.find(b'trimdat')))"` should print an offset in 0xC1000–0xC1FFF. 0xC1224 was seen on a Pro.
   - If any check fails, read again. If `trimdat` isn't found at all, stop and ask in the project's GitHub issues before going further.
5. Keep copies in two or more places, privately. They contain your pairing keys and MAC.
6. Power-cycle. The keyboard is now in update mode, waiting for a package. Finish by **returning to stock**:
   ```powershell
   py C:\smk37\skiff_install.py "C:\smk37\SMK-37 Elite_016.fwsc"
   ```
   Then confirm `--info` shows `SMK-37 Elite_016` and that keys, pads and wheels feel normal. This also proves the way back works on your unit.
   If Skiff's installer refuses the Elite stock file:
   - Try Vector37's installer with the same file: `py C:\smk37\fm1_install.py "C:\smk37\SMK-37 Elite_016.fwsc"`. Its block-count detection reads the Elite package correctly: I checked the marker bytes.
   - Then try M-VAVE's M-UPGRADE.
   - If neither works, ask in Skiff's GitHub issues.

   Meanwhile the keyboard is safe in update mode: only the staging area and the update record were written.

### 7.3 Dry run with an unmodified build
1. Build unmodified Vector37 with `MODEL=elite sh build.sh` (§4).
2. Install it: `py C:\smk37\fm1_install.py C:\smk37\vector37-elite.fwsc`, without `--yes`, so read the prompt.
3. Check that `--info` reports `SMK-37 Elite_700`. Play keys, pads, faders and wheels.
4. Return to stock: `py C:\smk37\fm1_install.py "C:\smk37\SMK-37 Elite_016.fwsc"`, then confirm `SMK-37 Elite_016`.

If both directions work, your toolchain, package format and install path are proven on your unit.

### 7.4 Your firmware, iteratively
1. First install = the rename-only commit (§5). Check the identity (`SMK-37 Elite_700`), the new MIDI port name, and that the installer still finds the device.
2. Then grow the synth in small steps:
   - Keys play 4 voices of one table.
   - Pads select the table.
   - Faders control the ADSR.
   - The mod wheel scans the frames.
   - Save/load presets, including the power-cut test.
3. Before every flash:
   - Run `sh tests/run_tests.sh …`.
   - Optionally run the browser simulator: `sh web/sim/build.sh`, which needs Emscripten.
4. Every few milestones, do one full round trip to stock V016 and back.

### 7.5 If something goes wrong

| Symptom | What to do |
|---|---|
| Install cut off (cable or power) | Reconnect and re-run the **same** command. The update record survives, and the loader resumes. |
| Your firmware crashes or hangs at boot | Hold **OCT− alone** while switching on: `recovery.c` starts a minimal USB updater without audio or UI. Repeated crash-resets also enter it automatically, and if recovery itself crashes the chip falls back to mask-ROM. Then install a fixed build or stock V016. An image that dies before reaching the app can't be caught this way, so use the next row. |
| Black screen, USB disk "WL82 UBOOT1.00" | Mask-ROM download mode. Nothing is lost. **Don't format.** Power-cycle first. If it persists, write back **only 0x4000–0x9CFFF** from *your* dump with jl-uboot-tool (erase/write/read back in whole 4 KiB sectors), or ask in the project's GitHub issues. genkigenki's `smk37-repair` tool is another route; on Windows it needs `chrome://flags/#use-winrt-midi-api`. |
| Keys, pads or wheels feel wrong after returning to stock | Restore 0xC1000–0xC1FFF from *your own* dump only. Calibration is unit-specific: never use someone else's. Wheels may also need recalibration in M-VAVE's settings. |

---

## 8. Licence obligations (short)
- Your fork is **GPL-3.0-only**, inherited from Vector37, SLOOP and Felucca. Keep `LICENSE` and all existing notices, and mark your changes with dates.
- If you share a `.fwsc`, also share the matching source and build scripts.
- The Terminus font is under SIL OFL 1.1: keep its notice if you keep the font.
- The JieLi SDK files that go into the package (`uboot.boot`, `cfg_tool.bin`, `eq_cfg_hw.bin`) are Apache-2.0.

## 9. Milestones checklist
- [ ] M0: WSL + toolchain + SDK; unmodified `MODEL=elite` build prints `identity SMK-37 Elite_700`; host tests pass.
- [ ] M1: Stock Elite V016 confirmed; two identical 1 MiB dumps with `trimdat`; stock round trip done.
- [ ] M2: Own-built unmodified Vector37 Elite installed, then back to stock.
- [ ] M3: Rename-only build (`wave4-elite.fwsc`) installed; new port name and owner tag; back to stock once.
- [ ] M4: 4 voices, one wavetable, keys only.
- [ ] M5: Pads → table, faders → ADSR, mod wheel → scan.
- [ ] M6: Presets with A/B saves; unplug-during-save test passes.
- [ ] M7: `MODEL=elite sh build.sh --release 0.1` gives identity `SMK-37 Elite_701`.

## Sources
- Vector37: https://github.com/genkigenki/Vector37 (commit 08742a4: `tools/build.py`, `firmware/hal/fm1_flash_map.h`, `firmware/src/storage.c`, `usb.c`, `bootguard.h`, `tools/fm1_install.py`)
- SMK-37 port guide (hardware, flash map, update/recovery, pitfalls): https://github.com/genkigenki/fm1-to-smk37 (`docs/01-hardware.md`, `02-update-and-recovery.md`, `08-pitfalls.md`); https://genkigenki.github.io/smk37/
- Skiff (Elite build, flash windows, `--uboot` backup, releases): https://github.com/illuminus5/skiff (`SMK37.md`, `BUILDING.md`, `tools/fm1_install.py`), https://github.com/illuminus5/skiff/releases
- M-VAVE SMK37 OPEN V01 dev kit (README, `sdk/Build.ps1`, `sdk/Package.cs`, `sdk/WebUpdate.js`, `sdk/synth.json`, `THIRD_PARTY.md`): https://open.m-vave.com/smk37-workbench.html
- Official Elite V016 package: https://yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Elite/SMK-37%20Elite_016.fwsc
- JieLi AC79 SDK: https://gitee.com/Jieli-Tech/fw-AC79_AIoT_SDK (tag `AC79NN_SDK_V1.2.1_2023-12-13`)
- jl-uboot-tool: https://github.com/kagaimiq/jl-uboot-tool
- Chip / original firmware analysis: https://gist.github.com/probonopd/18b3ed65a69d0229eb630c47d7e316dc
- Context: https://www.synthtopia.com/?p=155241, https://www.matrixsynth.com/2026/10/m-vave-smk-37-pro-elite-open-source.html
