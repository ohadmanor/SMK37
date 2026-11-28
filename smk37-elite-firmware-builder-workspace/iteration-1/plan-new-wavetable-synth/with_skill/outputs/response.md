The plan is in `plan.md`. I haven't written any firmware code yet. Short version:

**Start from Vector37 v0.3.2** (github.com/genkigenki/Vector37). I checked its source: it already has most of what your synth needs, and those parts have run on real SMK units:
- band-limited wavetables that morph smoothly between frames (exactly what a mod-wheel scan needs)
- ADSR envelopes and polyphony with a CPU guard
- pad events with RGB lights, faders with soft takeover, a self-calibrating mod wheel
- 16 save slots on the pads with power-safe flash storage
- an Elite build that already accepts the Elite's flash chip
- all the recovery paths, plus host tests and a browser simulator

The catch: it's GPL-3.0, so if you ever share a build you also have to publish the source. If that's a problem, the alternative is fm1-base, but that's much more work (section 1 of the plan).

**Build environment:** you don't have WSL yet (I checked). Builds only work inside WSL2 Ubuntu, not in Git Bash or plain Windows.
1. In PowerShell run as admin: `wsl --install -d Ubuntu-24.04`, then reboot.
2. In Ubuntu, the skill's `setup_wsl_toolchain.sh` installs the JieLi toolchain, the SDK files and Python.
3. Fork Vector37, clone it to `~/src` with `-c core.autocrlf=false`, and build it **unchanged** once so we know the setup works.

**Build command for your Elite** (inside WSL, at the repo root): `MODEL=elite sh build.sh` → `build/wavescan37-elite.fwsc`. Without `MODEL=elite` you get the Pro package, which would make your Elite report itself as a Pro. I run `fwsc_check.py --expect-model "SMK-37 Elite"` on every package before you get it.

**Making it yours:** section 4 lists every file and line to change. The main points:
- rename the main source file, the brand strings and the package name
- your own storage tag `WSCAN`, so you never read another firmware's saved data
- USB name "WaveScan SMK37" — it **must contain "SMK"** or the installers won't find the keyboard
- your own version number `SMK-37 Elite_600` (`_6XY` for releases)
- the update loader keeps `ota-SMK-37 Elite_700`, because that's what lets an interrupted install resume
- the hardware layer (flash protection, update loader, recovery combos) stays untouched

**Flash:** presets go in the firmware's own storage area (`0x9D000-0xAEFFF`): settings in one slot, presets in another, and a preset is only ~32 bytes. The wavetables are compiled into the firmware itself.
- **Never** written by anything: `0x0-0x3FFF` (boot), `0xC0000-0xC1FFF` (Bluetooth pairing and your unit's **factory calibration**, which can't be replaced), `0xF4000-0xFDFFF` (stock resources, needed to go back to stock) and `0xFF000+` (chip key, MAC).
- Also off-limits for us: the stock user area `0xC2000-0xEAFFF`. Writing there breaks the keys after a return to stock unless extra steps are taken.

**Getting it on safely:** section 6 is a checklist. Before the first install:
1. Make sure the Elite runs stock V016.
2. Enable the WinRT MIDI flag in Chrome/Edge.
3. Download M-Vave's official Elite V016 file and keep it as your way back.
4. Make a full flash backup with M-Flasher, twice, and verify both with `verify_dump.py`. Don't skip this.
5. Optionally, rehearse by installing the official Vector37 Elite package from the hub.

After that, each build installs with `python fm1_install.py wavescan37-elite.fwsc --port SMK`. If something goes wrong: rerun an interrupted install and it resumes; hold OCT- + OCT+ for 5 s to get into update mode; hold OCT- at power-on for USB rescue; M-UPGRADE + V016 takes you back to stock. Only ever install the `-elite` file, never an FM-1 package.

**Your next steps:** install WSL (admin + reboot) and fork Vector37 on GitHub. Then I can walk you through the setup and the unchanged baseline build. The backup can happen any time before the first install.

Four questions to start (the rest are in section 9):
1. What do you want to call it? "WaveScan37" is only a placeholder.
2. Is GPL-3.0 OK for you?
3. Should K2–K8 do something in version 0.1 (e.g. filter, LFO → scan, detune, effects), or stay unassigned for now?
4. When you tap a new wavetable pad while notes are sounding, should they switch immediately (with a short crossfade) or only the next notes?
