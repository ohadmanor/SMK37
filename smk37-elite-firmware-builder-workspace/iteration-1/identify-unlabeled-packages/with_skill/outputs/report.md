# What are fw-a, fw-b and fw-c? (M-Vave SMK-37 Elite)

Checked 2026-11-28. Nothing was installed or sent to the keyboard, and the three files were only read, never changed.

## Short answer

| File | What it actually is | On your Elite |
|---|---|---|
| **fw-a.fwsc** | **Makkuro37 0.3, SMK-37 Pro version** (official `makkuro37-0.3.fwsc`) | **Don't use it.** It would run, but afterwards your keyboard would report itself as an SMK-37 **Pro**, which makes going back to M-Vave's firmware harder. Use fw-c instead. |
| **fw-b.fwsc** | **Erik37 1.3 (grand piano), M-Vave FM-1 version** (official `erik37-fm1.fwsc`) | **NEVER install it.** It's for a different device (the FM-1) and is laid out for the FM-1's flash. On an SMK-37 it would erase your keyboard's factory calibration, which can't be downloaded again. |
| **fw-c.fwsc** | **Makkuro37 0.3, SMK-37 Elite version** (official `makkuro37-elite-0.3.fwsc`) | **This is the one.** It's the correct, undamaged, official Elite package. Do the checklist below before installing. |

Makkuro37 is a microtonal drone synth by genkigenki. The pads gate 8 drone voices, there's a CHAOS pad, 96 presets and tunings like just intonation, Pythagorean, 24-TET, maqam and gamelan. You can try it in the browser simulator on the hub (https://genkigenki.github.io/smk37/) before installing anything.

Tip: rename the files so this doesn't happen again: fw-a → `makkuro37-0.3-PRO.fwsc`, fw-b → `erik37-fm1-DO-NOT-USE-ON-SMK.fwsc` (or just delete it), fw-c → `makkuro37-elite-0.3.fwsc`.

## How I checked

1. **Package checker.** I ran each file through `fwsc_check.py --expect-model "SMK-37 Elite"`, a read-only checker that comes with the SMK-37 firmware skill. It decodes the identity hidden in the file, the model, the flash layout the package is built for, and the CRC checksums of the parts inside.
2. **Looked inside.** I decrypted the app area and read the text in it (firmware name, version, model strings).
3. **Compared fw-a and fw-c** byte by byte to see whether they're the same firmware.
4. **Compared against the official releases.** I took the SHA-256 fingerprint of each file and compared it with the `SHA256SUMS` lists published on GitHub by the author (genkigenki/Makkuro37 release v0.3 and genkigenki/erik37 release v1.3). **All three files match an official release exactly**, so your friend didn't modify them and they weren't damaged in transfer.

| | fw-a | fw-b | fw-c |
|---|---|---|---|
| Size | 651,195 B | 610,108 B | 651,199 B |
| SHA-256 | `9b17ea56…ae03cb` | `b89245ff…c2221b` | `f52f420c…bae5e` |
| Matches official file | `makkuro37-0.3.fwsc` (Makkuro37 v0.3) | `erik37-fm1.fwsc` (erik37 v1.3) | `makkuro37-elite-0.3.fwsc` (Makkuro37 v0.3) |
| Identity inside the package | `SMK-37 Pro_703` | `FM-1_480103` | `SMK-37 Elite_703` |
| Model | SMK-37 Pro | FM-1 | **SMK-37 Elite** |
| Flash layout | SMK-37 | **FM-1** | SMK-37 |
| Internal checksums (flash.bin, ota.bin) | OK | OK | OK |
| Checker verdict for an Elite | WARN (wrong model) | **FAIL (never install)** | **OK** |
| Newest release? | yes (v0.3, 2026-10-17) | yes (v1.3, 2026-11-13) | yes (v0.3, 2026-10-17) |

Full SHA-256:
- fw-a `9b17ea5647d009d421fe01d03384330a8dc52607ac510e5d3fcb045190ae03cb`
- fw-b `b89245ff8eac57ee0a86162995b3a45f196a348678988acd25a0bda241c2221b`
- fw-c `f52f420c3d385781692befc5e390ea78008710d38910e9a3651549ccf87bae5e`

## Details per file

### fw-a: Makkuro37 0.3 for the SMK-37 Pro

- Text inside: "Makkuro37 0.3", "by genkigenki", "MAKKURO37 USB RESCUE", preset and tuning names (DRONE CHOIR, TEMPLE, GAMELAN, MAQAM, CHAOS…).
- Model strings: app `SMK-37 Pro_703`, recovery screen `SMK-37 Pro_000`, update record `ota-SMK-37 Pro_016`, update loader `ota-SMK-37 Pro_700`. `_703` is Makkuro37's version number.
- It's built for SMK-37 hardware (correct flash layout), and the Pro and Elite are the same hardware, so it wouldn't break anything. But the keyboard would take the **Pro** name. After that, M-Vave's own updater (M-UPGRADE) would only accept the **Pro** factory firmware, so going back to stock gets more complicated. (It's fixable: the hub's "Flash another keyboard version" puts the Elite name back.) You have the Elite version right here, so there's no reason to use this one.

### fw-b: Erik37 1.3 for the M-Vave FM-1 (dangerous for you)

- Text inside: "ERIK37 1.3", "a grand piano for the FM-1", "Salamander Grand Piano V3", "fm1-base and felucca-bsp".
- Model strings: app `FM-1_480103` (`_4801xx` is erik37's numbering), update record `ota-FM-1_015`, loader `ota-FM-1_900`.
- **The flash layout is the FM-1's**: an app area of 0x93000 bytes, Bluetooth/calibration area at 0xE9000 and user area at 0xEA000. The SMK-37 keeps these in different places (app 0x9D000, calibration 0xC0000-0xC1FFF, stock resources at 0xF4000). Written to an SMK-37, an FM-1 layout **erases the factory key/pad/wheel calibration and the Bluetooth pairing data, and overwrites the area M-Vave's firmware needs to go back to stock**. Your calibration is measured at the factory for your specific unit and can't be downloaded again.
- Even if it didn't damage anything, it's built for the FM-1's controls, not your 37-key panel.
- If you want this piano on your Elite, the same erik37 v1.3 release has an Elite build, `erik37-elite.fwsc` (published SHA-256 `ef1a39f55d9645eac3511f3dfd8f42daf2b3b372806c0b34c46030988eb9b3ac`). I haven't checked that file. Get it from the author or the hub and check it the same way before installing.

### fw-c: Makkuro37 0.3 for the SMK-37 Elite (the safe one)

- Same text as fw-a, but the model strings are the Elite's: app `SMK-37 Elite_703`, recovery screen `SMK-37 Elite_000`, update record `ota-SMK-37 Elite_016` (the correct stock Elite name, which keeps the way back to M-Vave's firmware working), loader `ota-SMK-37 Elite_700`.
- Correct SMK-37 layout (app 0x9D000; calibration 0xC0000 and stock resources 0xF4000 left alone), both internal checksums OK, and it includes the community update loader, so an interrupted install can be resumed.
- **It's the same firmware as fw-a.** The two files are the same build. All differences are explained by the model name: "Elite" is 2 characters longer than "Pro" in three strings, which moves the data after those strings and updates the addresses that point to it. The only exception is a 2-byte value. The boot-area copy is identical.
- Checker verdict for "SMK-37 Elite": **OK**.

## Before you install fw-c (please don't skip these)

1. **Make sure it's really an Elite running M-Vave V016.** Open https://genkigenki.github.io/smk37/ in Chrome or Edge and press Connect. It should show `SMK-37 Elite_016`. If it shows `_013` or `_015`, first update to V016 with M-Vave's own updater (M-UPGRADE, from m-vave.com). If it says Pro or something else, stop and ask.
2. **Make a full flash backup first.** This is your insurance for the per-unit calibration. The easiest tool is **M-Flasher** (github.com/jvitkauskas/m-flasher, free):
   - On Windows it needs admin rights (UAC prompt). **Don't install any driver** (no Zadig/WinUSB), because that hides the disk M-Flasher needs.
   - Click DOWNLOAD MODE in M-Flasher. The keyboard goes dark and shows up as a USB disk "WL82 UBOOT1.00", which is normal.
   - Run **backup twice** to get two 1 MiB `.bin` files (they're saved in `Documents/M-Flasher/backups`).
   - Send me both files and I'll check them with `verify_dump.py`: same size, identical, and the calibration data present and sane.
   - Keep the backup in two places (for example the PC and a cloud drive or USB stick). It's unique to your unit.
   - Leave download mode by power-cycling or with M-Flasher's restart. Stock takes about 30 s to come back.
3. **Windows only: prevent the most common hang.** In Chrome/Edge open `chrome://flags/#use-winrt-midi-api`, set "Use Windows Runtime MIDI API" to **Enabled**, relaunch, and power-cycle the keyboard.
4. Use a USB **data** cable straight into the PC (no hub), and close DAWs or MIDI monitors that might be holding the keyboard.
5. Know what happens to your settings: on its first start, Makkuro37 clears M-Vave's stored settings area. **Calibration, Bluetooth pairing and the way back to stock are not touched.** (If you later switch to another firmware, Makkuro37's saved data is cleared the same way.)

## Installing

- The simplest route is the hub's web installer (https://genkigenki.github.io/smk37/ → Makkuro37 → Connect → Install) in Chrome or Edge, making sure the **Elite** version is the one selected. Because fw-c is byte-for-byte the official Elite package, you'd get exactly the same file. You'll see "switching to update mode", then Write, Restart, Done. Leave the cable plugged in and the tab open until it finishes.
- Don't install it with a raw flashing tool that writes the whole image. Use the hub's installer (or M-Vave-style updaters), which only write the app area.

## If something goes wrong

| What you see | What to do |
|---|---|
| Stuck at "switching to update mode" (Windows) | Known browser bug. End Chrome/Edge in Task Manager, reopen the hub, Connect, Install again. It resumes. |
| Install stopped part way (cable, closed tab) | Plug in, open the installer, Connect, Install again. It continues where it stopped. |
| Keyboard dark or keeps restarting after install | Hold **OCTAVE- + OCTAVE+ for 5 seconds** to enter update mode, then install again or go back to stock. |
| Want M-Vave's firmware back | Run M-UPGRADE with `SMK-37 Elite_016.fwsc` from m-vave.com. Because fw-c keeps the Elite identity, M-UPGRADE accepts it. |
| PC shows a "WL82 UBOOT1.00" disk and the screen is black | That's download mode, not a brick. M-Flasher can restore your backup. **Never use FM-1 files (like fw-b) to "fix" it.** |
| Anything else | Ask me with what you did last and what you see, or use github.com/genkigenki/fm1-to-smk37/issues or r/MVaveFirmware. The hub's install window has a "Copy log" button. |
