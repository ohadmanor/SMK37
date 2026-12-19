# <Name>

<One or two sentences: what it is and how it plays.> A firmware for the M-Vave SMK-37 (Pro, Elite, MKE-P37).

> Unofficial firmware, not affiliated with or endorsed by M-Vave. Install at your own risk.

## Install

1. Make a full flash backup first (M-Flasher, or the jl-uboot-tool method in the fm1-to-smk37 guide).
2. Your keyboard needs M-Vave's firmware **V016** for the first install (update with M-UPGRADE if it runs V013/V015).
3. Install the package for **your model** (Chrome or Edge, USB data cable, close DAWs):
   - web installer: <link>
   - or `python tools/fm1_install.py <name>-elite-X.Y.fwsc` (`pip install mido python-rtmidi`)

| Model | Package |
|---|---|
| SMK-37 Elite | `<name>-elite-X.Y.fwsc` |
| SMK-37 Pro (also Starrykey 37 Play) | `<name>-X.Y.fwsc` |
| MKE-P37 | `<name>-mke-X.Y.fwsc` |

Installing clears another firmware's stored data (and M-Vave's settings). Your keyboard's calibration and Bluetooth
pairing are never touched.

## Play

<Controls table: control → what it does. Keys, pads, K1..K8, faders, wheels, buttons, pedal, TRS jack.>

## Back to M-Vave's firmware

This firmware keeps your keyboard's model name, so M-Vave's updater M-UPGRADE installs the factory firmware directly
(download V016 for your model from m-vave.com). If every key reads "C" afterwards, use the Repair at
https://genkigenki.github.io/smk37/.

## If something goes wrong

- Interrupted install: plug in and run the installer again; it continues.
- Doesn't start: hold OCTAVE- at power-on (USB recovery), or hold OCTAVE- + OCTAVE+ for 5 s (update mode).
- Help: <issues link>, r/MVaveFirmware.

## Tested

<Exactly what was tested on which model and build, and what was not.>

## Build

```sh
sh build.sh                    # SMK-37 Pro
MODEL=elite sh build.sh        # SMK-37 Elite
MODEL=mke sh build.sh          # MKE-P37
sh tests/run_tests.sh
```
Linux or WSL2 with the JieLi toolchain (`sh tools/get_toolchain.sh`) and the AC79 SDK tool files (see BUILDING.md).

## Credits and licence

<Licence (GPL-3.0-only if derived from Vector37/Makkuro37/Felucca/SLOOP). Upstream credits: e.g. Vector37 / Makkuro37
by genkigenki; SLOOP by isod89; Felucca by Leo Kuroshita (Hügelton Instruments); fonts (Terminus, OFL); samples and
their licences.>
