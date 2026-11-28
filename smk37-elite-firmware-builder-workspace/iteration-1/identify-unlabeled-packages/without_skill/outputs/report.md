# What are fw-a, fw-b and fw-c?

All three files were analysed offline. No keyboard was connected and nothing was flashed.

## The short answer

| File | What it actually is | Built for | File intact? | Put it on your SMK-37 Elite? |
|---|---|---|---|---|
| `fw-a.fwsc` | **Makkuro37 0.3**, a custom synth firmware by "genkigenki" | **SMK-37 Pro** | Yes | **No.** It's the wrong model. |
| `fw-b.fwsc` | **ERIK37 1.3**, "a grand piano for the FM-1", also by "genkigenki" | **FM-1**, a different instrument | Yes | **No, definitely not.** It's for a different device with a different memory layout. |
| `fw-c.fwsc` | **Makkuro37 0.3** (same firmware as fw-a) | **SMK-37 Elite** | Yes | **This is the only one made for your Elite.** Read the caveats below before you use it. |

Suggested names, so this doesn't happen again (I did not rename your files):

- `fw-a.fwsc` -> `makkuro37-0.3_SMK-37-Pro.fwsc` (don't use on the Elite)
- `fw-b.fwsc` -> `erik37-1.3_FM-1.fwsc` (don't use on the Elite)
- `fw-c.fwsc` -> `makkuro37-0.3_SMK-37-Elite.fwsc`

### Heads-up: none of these is an official M-Vave update

All three are **third-party community firmware**. None is a stock M-Vave release. Their credit strings read "by genkigenki" and "fm1-base and felucca-bsp (MPL-2.0)".

- **Makkuro37** (fw-a, fw-c) turns the keyboard into a synth. Its strings include oscillator, filter (`LADDER`, `POLIVOKS`), effect (`SHIMMER`, `CHORUS`, `PHASER`, `FREEZE`, `SPRING`), tuning (`PYTHAG`, `SLENDRO`), sequencer (`STEP 1..5`) and voice settings, plus a serial console (`Makkuro37 0.3 console - 'help'`).
- **Version 0.3** suggests an early release.
- Installing it **replaces whatever your Elite runs now**.

If you only wanted an official M-Vave update, none of these three is that. Get it from M-Vave instead.

---

## How I worked out which is which

Each file holds several independent identity markers. Within each file they all agree, so nothing has been relabelled.

| Marker (where it lives) | fw-a | fw-b | fw-c |
|---|---|---|---|
| Hidden model tag in the package header | `SMK-37 Pro_703` | `FM-1_480103` | `SMK-37 Elite_703` |
| Model IDs compiled into the firmware | `SMK-37 Pro_000`, `SMK-37 Pro_703` | `FM-1_480103` | `SMK-37 Elite_000`, `SMK-37 Elite_703` |
| Update target name in the firmware | `ota-SMK-37 Pro_016` | `ota-FM-1_015` | `ota-SMK-37 Elite_016` |
| Update target name in the USB update loader | `ota-SMK-37 Pro_700` | `ota-FM-1_900` | `ota-SMK-37 Elite_700` |
| Firmware name / version | Makkuro37 0.3 | ERIK37 1.3 | Makkuro37 0.3 |
| USB name shown in update mode | "Makkuro37 Update" | "F...ucca Update" (partly compressed, probably "Felucca Update") | "Makkuro37 Update" |
| Flash memory layout | SMK-37 layout | different (FM-1) layout | SMK-37 layout (same as fw-a) |

### Is fw-c a real Elite build or a renamed Pro file?

It's a real Elite build. I decrypted the main program (`app.bin`) from fw-a and fw-c and compared them:

- **Strings:** the only text that differs is the three model-ID strings ("Pro" becomes "Elite"). That makes each string 2 bytes longer, 6 bytes in total.
- **Code:** the other 8,809 differing bytes are all explained by that change. Nearly every changed code word is a pointer that moved by exactly +6, and after offset 0x21B53 the two programs are byte-identical.

So fw-c is the same Makkuro37 0.3 code compiled for the Elite. It is not a hex-edited Pro file, and there are no hidden code changes.

---

## Integrity checks: is anything corrupted or truncated?

I decoded the package format and recomputed every checksum stored in the files. The format is a JieLi AC791N firmware image inside a small package header that lists two files, `flash.bin` and `ota.bin`.

| Check | fw-a | fw-b | fw-c |
|---|---|---|---|
| Package length field (= file size - 20) | OK | OK | OK |
| Package entry `flash.bin`: CRC-16 of the whole firmware image | OK (0x52C7) | OK (0xB04F) | OK (0xE9BF) |
| Package entry `ota.bin`: CRC-16 of the USB update loader | OK (0x792D) | OK (0xE14F) | OK (0x1E2D) |
| JieLi flash header + file list CRCs | OK | OK | OK |
| `uboot.boot` (bootloader) data CRC | OK | OK | OK |
| `isd_config.ini` (chip config) data CRC | OK | OK | OK |
| App directory entry CRCs | OK | OK | OK |
| `app_area_head` CRC | OK | OK | OK |
| `app.bin` (main program) CRC | OK (0x04BC) | OK (0x9359) | OK (0x46FD) |
| `cfg_tool.bin` CRC | OK | OK | OK |
| USB update loader inner header/data CRC | OK | OK | OK |
| Two checksum words in the 20-byte outer header | not verified* | not verified* | not verified* |

\*I couldn't identify which algorithm these two header words use. Every byte of actual content (the firmware image and the update loader) is covered by checksums that do match. The firmware's own updater also runs a header check and a dry run (the strings `CHECK HEAD` and `DRY RUN OK`) before writing anything.

**Bottom line:** none of the three files is damaged or truncated. All three are complete, internally consistent packages. They just target different devices.

The bootloader (`uboot.boot`) and chip config (`isd_config.ini`) are byte-identical in all three packages. They are all built for the same JieLi AC791N chip setup, so the chip doesn't tell them apart. The model IDs and the memory layout do.

---

## Why fw-a and fw-b are bad ideas for your Elite

### fw-a: SMK-37 Pro build

- **What it is:** the same code as fw-c, but it declares the device to be an SMK-37 Pro.
- **Most likely outcome:** the updater rejects it because the model doesn't match.
- **If it were forced on:** your Elite would identify itself as a Pro. That could get future Elite packages rejected, and anything model-specific would be wrong.
- **Verdict:** there's nothing to gain over fw-c, only risk.

### fw-b: FM-1 firmware

This one is the most dangerous. It's for another instrument and it lays out the flash memory differently.

| Region | Elite build (fw-c) | FM-1 build (fw-b) |
|---|---|---|
| Program | 0x00000-0x9D000 | 0x00000-0x93000 |
| Settings storage (VM) | 0x9D000-0xC0000 | **0x93000-0xE9000** |
| BTIF | 0xC0000-0xC1000 | 0xE9000-0xEA000 |
| USRTRIM | 0xC1000-0xC2000 | *(none)* |
| USRFLASH (user storage) | 0xC2000-0xEB000 | *(none)* |
| USR | 0xF4000-0xFE000 | 0xEA000-0xFC000 |

- **The overlap:** the FM-1 firmware's settings area sits on top of the Elite's `BTIF`, `USRTRIM` and most of `USRFLASH`.
- **The likely damage:** on first boot it would probably format or overwrite those areas as its own storage. The name `USRTRIM` suggests per-unit trim/calibration data, which can be hard or impossible to restore.
- **Wrong hardware too:** it was written for different hardware (different controls and keys).

---

## If you go ahead with fw-c: a checklist

1. **Make sure you want custom firmware.** Makkuro37 0.3 is a third-party synth firmware at an early version, and it replaces what the Elite runs now.
2. **Check where it came from.** Ask your friend where they downloaded it (author "genkigenki"). If the official release page lists a SHA-256 checksum, compare it with fw-c's: `f52f420c3d385781692befc5e390ea78008710d38910e9a3651549ccf87bae5e`. The package has checksums but **no digital signature**, so I can confirm it isn't corrupted, but not who built it.
3. **Have a way back first.** Before flashing, get the official M-Vave firmware/updater for the SMK-37 Elite, or confirm that the Makkuro37 installer can restore stock firmware.
   - The package holds a complete flash image, bootloader included, so this is a whole-chip write rather than a small app update.
   - I also can't verify that your Elite's current bootloader or encryption key matches the one these packages were built with. That's another reason to let the installer's own checks run.
4. **Use the installer this firmware expects.** The firmware refers to "the installer" / "web installer". **If it reports a model or header mismatch, stop.** Don't force it.
5. **Keep the connection stable.** Use a known-good USB data cable plugged directly into the computer (no hub), keep the laptop on mains power, and don't unplug anything until it says it's done.
6. **If something goes wrong,** there are recovery paths:
   - Makkuro37 has a `MAKKURO37 USB RESCUE` mode ("CONNECT USB / OPEN THE INSTALLER").
   - The JieLi bootloader has a USB update mode (`UBOOT (USB)`).
   - A failed app install is usually fixable by reinstalling from there. Expect your keyboard settings to be reset either way.

---

## Appendix: technical details

**Files analysed**

| File | Size (bytes) | SHA-256 |
|---|---|---|
| fw-a.fwsc | 651,195 | `9b17ea5647d009d421fe01d03384330a8dc52607ac510e5d3fcb045190ae03cb` |
| fw-b.fwsc | 610,108 | `b89245ff8eac57ee0a86162995b3a45f196a348678988acd25a0bda241c2221b` |
| fw-c.fwsc | 651,199 | `f52f420c3d385781692befc5e390ea78008710d38910e9a3651549ccf87bae5e` |

**Package layout I decoded**

- **0x000-0x013: outer header.** Two checksum words, a u32 length (= file size - 20), the constants 2 / 4 / 0x200, and the chip name "AC791N". It is XOR-scrambled with the JieLi CRC-16 keystream (seed 0xFFFF).
- **0x030-0x0E4: package file table**, scrambled the same way, with two entries:
  - `flash.bin`: offset 0x400 (+0x14), CRC-16/XMODEM
  - `ota.bin`: offset 0x9D400 / 0x93400 (+0x14), CRC-16/XMODEM
- **Hidden model tag:** the last byte of every 48-byte row in the header area (0x2F, 0x5F, ... 0x3BF). Byte *i* stores `character + (i + 1)`, and `}` is filler.
- **0x414 onwards: a standard JieLi flash image.**
  - A flash header and file list (each entry scrambled with seed 0xFFFF and checked with CRC-16/XMODEM) listing `uboot.boot`, `isd_config.ini`, `app_dir_head` (at 0x4000) and `key_mac` (at 0xFF000, device-resident, not in the package).
  - The app area (from 0x4000) is encrypted in 32-byte blocks with key `0x980F XOR (((offset - 0x4000) >> 2) & 0xFFFF)`.
  - The app directory lists `app.bin`, `cfg_tool.bin`, plus the reserved regions shown in the memory-layout table.
- **End of file: `ota.bin`,** a USB HID update loader (`usb_hid_ota.bin`, magic `FELUCCA-LOADER-1`) with its own CRC-checked header and USB descriptors (vendor string "Hügelton Instruments").

**Limitations**

- I could not identify the algorithm behind the two checksum words in the 20-byte outer header (everything they would protect is otherwise verified).
- I can't vouch for who built these files. There is no signature, only checksums.
- I can't confirm your Elite's hardware revision, bootloader or encryption key, because no device was connected and none was probed.
