# Install, backup, recovery, return to stock

Sources: fm1-to-smk37 `docs/02-update-and-recovery.md`, the hub's help/repair pages, genkigenki/smk37-repair,
jvitkauskas/m-bootloader and m-flasher (snapshot 2026-11). The **owner does every hardware action**; you prepare
packages, explain steps, read logs, and verify files with the bundled scripts.

## Contents
1. Before the first install · 2. Full flash backup · 3. Installing a package · 4. Troubleshooting table ·
5. Return to stock · 6. "Every key reads C" and the repair · 7. Deep recovery (download mode, dongles) ·
8. m-bootloader and M-Flasher · 9. Windows specifics · 10. What a firmware must do so recovery keeps working

## 1. Before the first install (checklist to walk the owner through)

1. **Which model?** SMK-37 Elite → use the `*-elite*.fwsc` package. Check it:
   `python scripts/fwsc_check.py PKG.fwsc --expect-model "SMK-37 Elite"` → must say `OK` and `board smk`.
   A Pro package on an Elite "works" but the keyboard then reports SMK-37 Pro and M-UPGRADE only offers Pro factory
   firmware afterwards (the hub calls fixing this "Flash another keyboard version": install the same firmware under
   the right model). Starrykey 37 Play uses the Pro package.
2. **Stock version:** the first custom install needs M-Vave **V016**. On V013/V015, update with M-Vave's M-UPGRADE
   first. (Connect on the hub's firmware page shows the running identity, e.g. `SMK-37 Elite_016`.)
3. **Full flash backup** (section 2), verified with `scripts/verify_dump.py`. Never suggest skipping it.
4. **Tell the owner:** the first boot of a Felucca-family firmware clears the stock settings area (untagged data);
   calibration, Bluetooth pairing and the way back to stock are untouched. There is no TRS MIDI IN on the SMK.
5. USB **data** cable directly to the PC (no hub), Chrome or Edge for web installers, close every other app that
   holds the keyboard's MIDI ports (DAWs, MIDI monitors).

## 2. Full flash backup

The flash is 1 MiB; `0xC0000-0xC1FFF` (Bluetooth pairing + factory calibration) and `0xFF000-0xFFFFF` (chip key,
MAC) are **unique to the unit** and cannot be downloaded again.

### Option 1 — M-Flasher (easiest; MIT; Windows/macOS/Linux GUI + CLI)
- Uses the chip's mask-ROM download mode (`WL82 UBOOT1.00`, USB `4C4A:8057`). Windows: needs admin (UAC prompt), **no
  driver install** (don't install Zadig/WinUSB for this device: it would hide the disk M-Flasher needs).
- Enter download mode: stock FM-1 015 / SMK-37 Pro or Elite 016 or a Felucca-family firmware → M-Flasher's
  DOWNLOAD MODE button / `m-flasher download-mode` (sends the soft key on the first MIDI port). Felucca/SLOOP/
  Snoop37 running: hold OCTAVE- + OCTAVE+ 5 s (sequencer stopped). With m-bootloader: hold SEQ REC at power-on.
- `m-flasher backup [DIR]` → 1 MiB `.bin` + `.json` (SHA-256, unit UID) in `Documents/M-Flasher/backups`. It
  verifies the read against the chip's CRC32. Leave download mode: power-cycle or `m-flasher restart` (stock SMK
  takes ~30 s to reappear).

### Option 2 — jl-uboot-tool (kagaimiq, Python; needs root on Linux / elevated shell on Windows)
Method A (before anything custom is installed, preferred):
1. Run only the **check step** of an install of a custom SMK package (identity query, enter upgrade, serve reads):
   the stock app accepts it and restarts into the custom update loader (`ota-SMK-37 Elite_9xx`). Nothing in the app
   area is rewritten yet.
2. Send the loader the UBOOT soft key `F0 22 24 35 7D F7` → the keyboard re-enumerates as USB disk
   `WL82 UBOOT1.00` (verified). (The stock *app* ignores this key; the Felucca/SLOOP loader and app understand it.)
3. Device: `/dev/sgN` (Linux) or `\\.\PhysicalDriveN` (Windows, the disk named WL82 UBOOT).
4. `python3 jluboottool.py --device <dev> --chip wl82 "read 0 0x100000 smk37-dump-1.bin"` and again to
   `smk37-dump-2.bin`. Note the JEDEC id it prints (0xEB6014 on the tested unit).
5. `python scripts/verify_dump.py smk37-dump-1.bin smk37-dump-2.bin` → both 1 MiB, same SHA-256, `trimdat` at
   0xC1224, curves strictly rising.
6. Store the dump in two places. Power-cycle: the custom loader comes back (the update record is still there) →
   finish the custom install, or install the stock package to stay stock.

Method B (custom Felucca-family firmware already running): hold OCTAVE- + OCTAVE+ 5 s while stopped, or type
`uboot yes` in the USB serial console → UBOOT. The dump then lacks the stock app area (restorable from the stock
package) but still holds the unit-unique ranges.

## 3. Installing a package

| Route | When | Notes |
|---|---|---|
| The hub's web installer (genkigenki.github.io/smk37) | firmwares listed there | Connect → Install; resumes if interrupted; "Flash another keyboard version" picks Pro/Elite/MKE |
| The author's web installer | community firmwares (BB-37: thebigbeat.app/elite/install/, SLOOP Multichannel, NOTE RUSH 37, PP37) | follow their page |
| `tools/fm1_install.py` (Felucca/SLOOP CLI, needs `pip install mido python-rtmidi`) | your own builds | `python tools/fm1_install.py build/x-smk37-elite.fwsc [--port SMK] [--yes]`; `--info` prints the running identity; `--force` only for packages without the Felucca loader (stock return); exit 6 = wrong model / foreign loader |
| M-Flasher `firmware PKG.fwsc` | any package, also with no working firmware | writes via download mode; shows changes, typed `yes` |
| m-bootloader MIDI mode | no firmware runs; m-bootloader installed | browser installers work against it; **an Elite installed this way then reports as a Pro** |

During install: "switching to update mode" (stock app hands over to the loader), then Write, Restart, Done. Leave
the cable in and the tab open. Interrupted → power-cycle, run the installer again: the loader resumes.

## 4. Troubleshooting (find what you see, top to bottom)

| Symptom | Fix |
|---|---|
| Install stopped part way (cable, power, closed tab) | Plug in, open the installer, Connect, Install again: it continues |
| Hangs at "switching to update mode" from M-Vave's firmware (Windows Chrome/Edge) | Known browser bug when stock restarts into update mode. Kill the browser in Task Manager, reopen, Connect, Install: the keyboard waits in update mode. Prevent it: section 9 |
| First install refused / odd behaviour on stock V013/V015 | Update to V016 with M-UPGRADE first |
| New firmware doesn't start (dark or restarting) | Hold OCTAVE- + OCTAVE+ 5 s: most Felucca-family firmwares open their update mode → install again, or go back to stock. SLOOP-based firmware counts failed boots: after 2 → USB recovery screen (identity `SMK-37 Pro_000`), after 3 → UBOOT |
| Keyboard is in another firmware's update mode | Power-cycle (its firmware starts again), or finish with that firmware's own updater / M-UPGRADE (the SLOOP CLI refuses foreign loaders) |
| Back on stock, every key reads "C", synth silent | Key mapping damaged → section 6 (Repair) |
| After the repair the wheels don't respond | Run the wheel calibration in M-Vave's settings once |
| Black screen; PC sees USB disk "WL82 UBOOT1.00" | That's mask-ROM download mode, the keyboard is not lost. **Never use FM-1 factory files on an SMK-37.** Ask in r/MVaveFirmware or github.com/genkigenki/fm1-to-smk37/issues with what was done last; M-Flasher can restore a backup / install a package from here |
| Black screen, nothing on USB | USB_KEY dongle (section 7) — ask the community first |
| Installer doesn't find the keyboard | Use Chrome/Edge; data cable; close DAWs; the port-name filter must include the running firmware's USB name; "Search all MIDI ports" on the hub |
| Still stuck | Every hub install window has **Copy log** → paste into a GitHub issue or the hub's feedback box |

## 5. Return to stock

- Firmwares that follow the kit keep the model name, so **M-UPGRADE** (M-Vave's updater) installs the factory
  firmware directly. Elite V016: `https://yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Elite/SMK-37%20Elite_016.fwsc`
  (the owner downloads it from M-Vave; never commit or ship it). Check: `fwsc_check.py` reports
  `known_stock SMK-37 Elite V016 (official)`.
- If M-UPGRADE refuses (another firmware, wrong model name): the hub's "Back to the M-Vave firmware" drop zone
  installs the official `.fwsc` (it never touches calibration or pairing), or the SLOOP CLI with `--force`, or
  M-Flasher `firmware`.
- With m-bootloader installed, M-UPGRADE on an SMK running Felucca-family firmware fails with `FAILED -5` (boot
  area differs) — use M-Flasher restore/install instead.
- Calibration survives because a correct custom firmware never wrote `0xC0000-0xC1FFF`. Data left behind in VM /
  USRFLASH: for a clean state restore those ranges from the Method A dump in UBOOT, or see section 6.

## 6. "Every key reads C" and smk37-repair

**Cause.** Stock keeps its key mapping/presets in USRFLASH `0xC2000-0xEAFFF` (globals at 0xC2000 magic `A3 3A`,
8 presets at `0xC3000 + n*0x5000`, wheel bytes at 0xC2060/0xC2080) and trusts it while the end marker
`usrdata\0` at **0xEAFF8** (sector 0xEA000) exists. A firmware that overwrote that area but left the marker →
stock reads garbage → every key "C". If the marker is missing, stock rebuilds a clean mapping — but its 64 KiB
erases also wipe BTIF (0xC0000), USRTRIM (0xC1000) and the wheel bytes.

**The repair** (genkigenki.github.io/smk37 → Repair, ~10 min, MPL-2.0 source github.com/genkigenki/smk37-repair):
0. Windows: switch Chrome to WinRT MIDI first (section 9). 1. Connect. 2. Drop M-Vave's V016 for the model.
3. Press Repair — it runs five installs by itself: (1) repair firmware **stashes** BTIF + USRTRIM + wheel bytes to
`0xF0000-0xF3FFF` (with the unit's flash UID and MAC) and releases the marker; (2) V016 rebuilds the mapping;
(3) repair firmware again; (4) **restores** calibration/pairing only for the same chip (UID/MAC match), via
dedicated guarded RAM routines; (5) V016 again. Idempotent and power-cut safe: if it stops, press Repair again.
Afterwards some units need M-Vave's wheel calibration once.

## 7. Deep recovery

| Situation | Path |
|---|---|
| Firmware runs | soft key / OCT-+OCT+ 5 s / `uboot yes` → UBOOT |
| App broken but SPL + header fine | Felucca-family boot-fail counter → recovery screen → UBOOT; or m-bootloader recovery menu |
| SPL or app header broken | mask ROM enters UBOOT by itself |
| Nothing on USB at all | JieLi **USB_KEY dongle**: an RP2040 (Pico/XIAO) that pulses the boot key on D+/D- at power-up — FM-1 Transporter (kurogedelic), MvaveFM1Unbricker (Quixotic7). Built for the FM-1; same chip/boot ROM, not yet documented on an SMK |

Writing flash in UBOOT (jl-uboot-tool / M-Flasher): never write `0x0-0x3FFF`, `0xC0000-0xC1FFF`, `0xFF000-0xFFFFF`
except restoring the unit's *own* dump after damage; whole 4 KiB sectors; erase → write → read back and compare.
Restore the stock app from a Method A dump: write `0x4000-0x9CFFF` (`erase 0x4000 0x99000`, `write 0x4000
app-area.bin`, `read 0x4000 0x99000 check.bin`). Without such a dump install the stock package normally.
Never copy one unit's calibration to another unit or into a distributed image.

## 8. m-bootloader and M-Flasher (jvitkauskas, MIT)

**m-bootloader** replaces JieLi's second-stage bootloader (`uboot.boot` in 0x0-0x3FFF) — FM-1 and SMK-37 Pro/Elite
(one SMK build; Elite hardware not verified; MKE-P37 not mentioned). At power-on hold **SEQ REC** → ROM download
mode; **SEQ PLAY** → recovery menu (`<` `>` move, SEQ PLAY select): BOOT APP, DOWNLOAD MODE, MIDI MODE (USB
`1209:0002`, answers the M-UPGRADE pull protocol as `ota-SMK-37 Pro_900` so browser installers work with no
firmware), BOOT ANYWAY (one-shot CRC bypass), SD CARD (mod only). It CRC-checks the app's files before boot.
Calibration guard (SMK): copies USRTRIM to `TRIMCOPY` at `0xFF000-0xFF23C` on first start and restores 0xC1000 at
the next boot if `trimdat` disappears (does not restore BTIF, wheel bytes, presets).
- Risk: it **writes the boot area** (0x0-0x3FFF) — an interrupted write needs a USB_KEY dongle. Back up first.
  Install: `m-flasher bootloader --file smk37-uboot.boot`, or the M-UPGRADE packages `smk37-elite-uboot.fwsc`.
  Official M-Vave updates put the stock bootloader back (reinstall after). Stock back: `m-flasher bootloader --stock PKG.fwsc`.
- Firmware rules with m-bootloader present: keep valid file CRCs, entry at 0x02000120, single bank, don't trash the
  retained RAM area `0x01C7FD80+`, **never erase sector 0xFF000**, and don't give SEQ REC / SEQ PLAY
  held-at-power-on a meaning of your own.

**M-Flasher** CLI: `find`, `info`, `download-mode`, `restart`, `backup [DIR]`, `restore BACKUP.bin`,
`firmware PKG.fwsc`, `bootloader [--stock PKG | --file UBOOT.boot]`, `run-ram IMAGE --addr 0x01C28000`; options
`--board fm1|smk37`, `--yes`, `--keep-bootloader`. Safety: full verified read + fsynced backup before any write;
only changed 4 KiB sectors; restoring another unit's backup keeps this unit's `0xC1000-0xC1FFF` and `0xFF000+`
(BTIF and presets are not protected that way). Warning it documents: custom packages often carry a stand-in boot
area that their own installers never write — installing such a boot area would leave the unit dark (M-Flasher
refuses it). A web beta exists (m-apps) that can't write boot/key/calibration areas.

## 9. Windows specifics

- **Chrome/Edge freeze when stock restarts into update mode:** open `chrome://flags/#use-winrt-midi-api`, set
  "Use Windows Runtime MIDI API" = Enabled, Relaunch, power-cycle the keyboard. If it still freezes: end the
  browser in Task Manager, reopen, Connect, press Install/Repair again — it resumes.
- WebMIDI needs Chrome or Edge and the MIDI/SysEx permission for the site.
- MIDI port names show as `SMK-37 Elite`, `MIDIIN2 (SMK-37 Elite)`, `MIDIOUT2 (...)`: match by substring. Stock
  exposes 3 MIDI ports; the update/soft key talks to the first one.
- UBOOT disk: Windows' own mass-storage driver; tools need an elevated shell. No Zadig.
- Builds run in WSL2, not Git Bash (see toolchain reference). USB devices are not needed inside WSL: installers run
  on Windows (browser, or Windows Python with mido + python-rtmidi).

## 10. What your firmware must do so recovery keeps working

- Keep the model identity of the keyboard (Elite package for an Elite) so M-UPGRADE accepts stock again.
- Never write the protected ranges; keep the allow-list + `_Static_assert`s + RAM-driver guard.
- Understand OCTAVE- + OCTAVE+ held 5 s (when idle) → update mode / UBOOT, and the soft key `F0 22 24 35 7D F7`;
  keep a boot-failure counter → recovery screen if you can (Felucca/SLOOP do this).
- Prefer storing data in the VM window `0x9D000-0xBAFFF`. If you write USRFLASH `0xC2000-0xE9FFF`, **erase the
  marker sector 0xEA000 before the first write** (fm1-base `st_stock_release()`), otherwise a return to stock gives
  "every key C"; document that a return to stock then needs smk37-repair (or m-bootloader's guard) to keep the
  calibration.
- Installers: check the model on every path (install and resume), parse identities to the first NUL, match port
  names by substring and include your firmware's USB name.
