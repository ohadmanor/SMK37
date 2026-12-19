# Packages, identities, update protocol

How an SMK-37 learns which firmware it runs, how packages are built and checked, and how installers decide what
may be written. Sources: fm1-to-smk37 docs/02, SLOOP/Felucca `tools/fm1_install.py`, `web/fm1ota.js`,
`web/fm1pkg.js`, `tools/fm1pkg_make.py`, the originals and community repos (snapshot 2026-11).

## 1. Identity strings per model

`MODEL=elite` (or `--model elite`) changes **only** these strings (via `-DSMK_MODEL="SMK-37 Elite"`) and the output
file stem. Code, layout and hardware handling are byte-identical across Pro / Elite / MKE-P37.

| What | SMK-37 Pro | **SMK-37 Elite** | MKE-P37 | FM-1 |
|---|---|---|---|---|
| Stock app identity | `SMK-37 Pro_016` | `SMK-37 Elite_016` | `MKE-P37_016` | `FM-1_015` |
| Custom app (dev / release), Felucca-family `_9` | `SMK-37 Pro_900` / `_9XY` | `SMK-37 Elite_900` / `_9XY` | `MKE-P37_900` / `_9XY` | `FM-1_900` |
| Custom update loader | `ota-SMK-37 Pro_900` | `ota-SMK-37 Elite_900` | `ota-MKE-P37_900` | `ota-FM-1_900` |
| Recovery screen | `SMK-37 Pro_000` | `SMK-37 Elite_000` | `MKE-P37_000` | `FM-1_000` |
| Update-record name (`OTA_PARM_ID`) the custom app writes before handing over | `ota-SMK-37 Pro_016` (18 B) | **`ota-SMK-37 Elite_016` (20 B)** | `ota-MKE-P37_016` | `ota-FM-1_015` |
| Package file (port convention) | `<p>-smk37.fwsc` | `<p>-smk37-elite.fwsc` | `<p>-smk37-mke.fwsc` | `<p>.fwsc` |

The update record name must be the *stock* one for the model (`_016`): the loader reads its USB name from it, and
M-Vave's tool must recognise the official loader during a return to stock. Starrykey 37 Play: use the Pro build
(its `STARRYKEY-37 PLAY_016` doesn't fit 20 identity blocks).

**Identity rules:** at most **20 characters** (`SMK-37 Elite_` uses 13 → 7 left for the number); no character at
position i may satisfy `(ord(c) + i + 1) & 0xFF == 0x7D` (that's the "unused" marker); parse identities up to the
first NUL; compare models by the text before `_` (the space in "SMK-37 Pro" is fine with `([^_]+)_(\d+)`).

## 2. Version-number families (pick your own for a new firmware)

Installers and the hub tell firmwares apart by `Model_NNN`.

| Suffix | Who |
|---|---|
| `_000`..`_099` | M-Vave stock (`_000` also = Felucca-family recovery screen) |
| `_900` / `_9XY` | SLOOP and Felucca-layer ports (X0X too) |
| `_91N` Felucca · `_920` ChoralRoot · `_93N` sloopDX · `_95XY` OberVave · `_97N` zp12 · `_98N` a Doom port · `_99N` Dinghy | (as reported by the community notes; may drift) |
| `_8XX...` | FoMni |
| `_7XY` | genkigenki originals (Makkuro37 `_703`, Vector37, noterush37 — they share `_700`) |
| `_5XY` | Speak37 |
| `_4801XX` | erik37 (fm1-base `id_prefix`) · `_490101` smk37-repair |
| `_3737NNN` | BB-37 (own installer) |
| bare `SMK-37_9NN` | ChanceTheMaker's ports (different updater; never written by Felucca-family installers) |

**Resume rule:** Felucca-family installers resume an interrupted install only for *their* loaders:
`ota-(FM-1|SMK-37 Pro|SMK-37 Elite|MKE-P37)_[789]\d\d` (3 digits). So keep the **loader** identity at
`_7xx`/`_9xx` (e.g. `ota-SMK-37 Elite_900`) even if the app identity uses a longer number, or ship your own installer.

## 3. The `.fwsc` container

A JieLi UFW image (header, `flash.bin`, `ota.bin`, resources) with the identity woven in:
- The file start is split into **0x30-byte blocks**: bytes 0x00..0x2E payload, byte 0x2F a marker. Marker of block
  i = `identity[i] + i + 1` (mod 256) while identity characters remain, then `0x7D`.
- The device reads the **logical image** = the file with the marker bytes removed.
- Block counts: FM-1 stock, Felucca/SLOOP builds, **all custom SMK builds, and the SMK-37 Elite V016 stock** = 20
  blocks; **SMK-37 Pro / MKE-P37 / Starrykey V016 stock = 36** (identity + 22 x 0x7D). Robust rule: count blocks
  while `i < 20` or the marker is 0x7D, check the CRCs of flash.bin and ota.bin in the result, else fall back to 20.
- UFW header: JieLi ENC stream cipher (key 0xFFFF, CRC-16 polynomial 0x1021 stepping); file entries 0x50 bytes:
  type (0 = flash.bin, 100 = ota.bin, 50 = USR, 52 = isd_config.ini), CRC16, offset, size, name at +0x40. CRC-16/
  XMODEM. **Only flash.bin and ota.bin CRCs match the bytes served** in stock packages; checking the others rejects
  every stock package.
- `flash.bin` is the encrypted flash image (SFC cipher with chip key 0x980F); its region table at flash
  0x4060-0x411F tells the board: SMK = PRCT 0x9D000, BTIF 0xC0000, USR 0xF4000/0xA000; FM-1 = 0x93000, BTIF 0xE9000,
  USR 0xEA000.
- Felucca-family packages contain the marker `FELUCCA-LOADER-1` (their loader); stock packages don't (the SLOOP CLI
  needs `--force` for those).

**Check any package with** `python scripts/fwsc_check.py PKG.fwsc --expect-model "SMK-37 Elite"` — it decodes the
identity, block count, CRCs, board layout and known stock hashes. BB-37's `board/verify.py` is a fuller example
(checks stub hashes, loader, region table, boot marker).

## 4. Update protocol (USB-MIDI SysEx, M-UPGRADE compatible)

Framed messages: `F0 pack7( 00 59 cmd len(3 LE) body checksum ) F7`; pack7 = 8-bit to 7-bit, LSB first; checksum
= inverted 8-bit sum of the body.

| Message | Bytes | Notes |
|---|---|---|
| Identity query | `F0 00 32 45 00 00 00 40 7F F7` | reply cmd 0x11, 34 bytes unpacked, text at 6..32 (zero padded) |
| Enter upgrade | `F0 22 24 35 7F F7` | same on FM-1 and SMK |
| Read request (device → host) | cmd 0x30: flags, addr (4), len (3), ≤ 512 B | host answers cmd 0x30 with the same address + data from the **logical image** |
| Handshake | device reads 8 bytes at `0xE0000000` (check done) / `0xF0000000` (write done) | host answers `success\0` |
| UBOOT soft key | `F0 22 24 35 7D F7` | Felucca/SLOOP app + loader (not the stock *app*) → mask-ROM download mode |
| m-bootloader extra | `F0 22 24 35 7E F7` | restart (m-bootloader MIDI mode) |

Flow: (1) the running app pulls and checks the package, copies its `ota.bin` loader to staging (SMK `0xBB000`,
5 sectors; record at `0xBFF00`), writes the update record, resets; (2) the second-stage bootloader starts the
loader, which enumerates under the record's name (USB 4D4A:4155 for stock; Felucca loader 1209:0002), pulls the
package again and writes the app area `0x4000-0x9CFFF`, removes its records, resets; (3) the new app runs.
Power loss in (2) → the record survives → run the installer again to resume. The stock app resets after the check
step even when the handshake fails; the SLOOP loader is stricter.

## 5. What an installer must enforce (hard rule 9 of the kit)

- Read the **board from the package contents** (flash.bin length + region table), never from an identity: a stock
  FM-1 package on an SMK-37 **erases BTIF/USRTRIM (calibration) and overwrites USR**. Never write an FM-1 layout to
  an SMK, or the reverse.
- Model rule: same model, or the same-keyboard rule (`SMK-37[ +].*|MKE-P37|STARRYKEY-37.*` are one keyboard). Prefer
  the exact model; a Pro package on an Elite makes it report Pro.
- `install()` **and** `resume()` (device already in update mode) both check the loader's model against the
  package; without the package's identity, write nothing. Test both paths (wrong model, missing identity).
- Only resume your own family's loaders; refuse foreign loaders ("finish with its own updater / M-UPGRADE").
- Port filters: substring, case-insensitive; include `smk`, `elite`, `mke-p37`, `starry`, the loader names and your
  firmware's USB name (the SLOOP `PORT_RE` is `fm-1|smk|elite|mke-p37|starry|felucca|sloop|clipper|melodee|fomni|x0x|
  makkuro|maku|rainbow|snoop|vector|vox|ota|composite|sinco|usb-midi`). **Name your USB-MIDI port with "SMK"** (or
  another listed word) or the common installers won't probe it.
- Ambiguity (BB-37 policy, good practice): refuse two ports with the same name or more than one matching keyboard.
- Pin known stock files by SHA-256 for the return to stock (Elite V016 `b2ee38ab…99cb6`).

## 6. Store ownership (data families)

Felucca-family SMK builds tag their store at **0xAF000**: 16 bytes `SMK37DATA` + family (1..7 chars `[A-Z0-9]`,
NUL-padded; a 7-letter family fills all 16 — compare 16 bytes, not `sizeof`). On boot `st_owner_check()` erases the
store if the tag is another family's (or untagged with `FELUCCA_DATA_UNTAGGED_OK 0`), then writes its own tag —
so switching firmwares clears the other's data, and the first install clears the stock settings. Set the family
with `FELUCCA_DATA_FAMILY` (env/`-D`; OberVave's build.py calls it `SMK_DATA_FAMILY`). fm1-base tags
`SMK37DATAFM1B:` + app name (≤ 17 chars). Share a family with another firmware only if the settings layouts match
byte for byte.
