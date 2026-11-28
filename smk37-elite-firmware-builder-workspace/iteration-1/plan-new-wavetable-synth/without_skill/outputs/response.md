I've written the plan to `plan.md`. Nothing has been sent to a keyboard, and I didn't write any firmware. One thing up front: no public source confirms any community firmware running on an Elite yet, so the plan starts with a backup and a round trip to stock before your own build goes on.

**Codebase: start from Vector37** (github.com/genkigenki/Vector37, GPL-3.0, commit `08742a4`).
- It already has wavetable oscillators: banks of 32 frames, with the two neighbouring frames crossfaded per voice. Your mod-wheel scan is a remap, not new DSP.
- It has the SMK-37 board layer, a 16-slot preset store with A/B saves, and an `elite` build target.
- I ruled out M-VAVE's own SMK37 OPEN kit, even though it builds natively on Windows. Its sound engine is a closed binary (`"sealed_audio_api": true`), and its hash-locked build script refuses to build unless their whole groovebox stays in. Your synth would end up bolted onto their groovebox.

**Build environment.** The JieLi toolchain is Linux-only, so you need WSL2 Ubuntu:
- `wsl --install -d Ubuntu-24.04`
- then `sh tools/get_toolchain.sh`
- then clone the AC79 SDK tag `AC79NN_SDK_V1.2.1_2023-12-13` from Gitee.

Clone with `core.autocrlf=false`, and build in the Ubuntu terminal, not Git Bash. You'll run the installer from Windows Python, because WSL2 can't see USB MIDI.

**Build command:** `MODEL=elite sh build.sh` produces `build/vector37-elite.fwsc`. Before using a package, check that the last line of the build output says `identity SMK-37 Elite_700`. If it says `Pro`, don't flash it.

**Making it yours:**
- Rename the source file, the output name, the version, the splash text and the USB port names.
- Give it its own data-family tag (e.g. `WAVE4`, so the tag becomes `SMK37DATAWAVE4`).
- Add your new port name to the installer's `PORT_RE` in the same commit. Otherwise the installer can lose track of the keyboard mid-install.
- Keep these unchanged: the `SMK-37 Elite_` identity prefix and the `_7XY` numbering (they are your way back to factory firmware), plus the update loader and the flash guard.

**Flash:**
- Presets go in A/B sector pairs inside 0x9D000–0xBAFFF. Use 0x9F000/0xA0000 for your bank, and leave the owner tag at 0xAF000.
- Never write 0x0–0x3FFF (boot), 0xC0000–0xC1FFF (Bluetooth pairing and **factory calibration**), 0xF4000–0xFDFFF (stock resources) or 0xFF000+ (key_mac).
- Keep 0xBB000–0xBFFFF for the updater only.
- I read this map directly out of M-VAVE's official Elite V016 package (SHA-256 `b2ee38ab…cb6`), and it matches the Pro's.

**Getting it on safely:**
1. Confirm the keyboard reports `SMK-37 Elite_016`.
2. Take a full flash backup: Skiff's installer in `--uboot` mode, then read 1 MiB twice with jl-uboot-tool. The two dumps must match and contain `trimdat`. If Windows offers to format the "WL82 UBOOT1.00" disk, cancel.
3. Return to stock once, to prove the way back.
4. Do a dry run with unmodified Vector37 and return to stock again.
5. Only then install your own build, in small steps.

Two warnings: the community installer will happily put a Pro build on an Elite, so always pick the `-elite` file. And never install an FM-1 package on this keyboard: it erases the calibration. If a build won't start, hold OCT− alone while switching on to get a rescue updater.

The plan also covers where each part of your spec goes in the code, the wavetable memory budget, the GPL obligations, a recovery table and a milestone checklist.
