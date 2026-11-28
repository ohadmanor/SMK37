**No, you almost certainly didn't brick it.** Chrome on Windows has a known bug where it freezes at exactly "switching to update mode". At that point the M-Vave firmware has already handed the keyboard over to the Snoop37 updater, which is now waiting for Chrome to send the firmware. A black screen is what that waiting looks like. This install never touches the boot area or your keyboard's calibration, and the installer resumes from where it stopped.

The short version:

1. **Kill Chrome.** Press Ctrl+Shift+Esc, select Google Chrome, then click End task. End every Chrome entry if there's more than one.
2. **Stop it happening again.** Reopen Chrome and go to `chrome://flags/#use-winrt-midi-api`. Set "Use Windows Runtime MIDI API" to **Enabled**, then click **Relaunch**.
3. **Power-cycle the keyboard** with its power switch (off, wait 5 s, on). Unplugging USB isn't enough because it has a battery. The screen stays black, which is fine.
4. **Did you make a backup before you started?** If not, do one now with M-Flasher (Download mode, then Backup twice). Right now Snoop37 hasn't been written yet, so it's a good moment. Your unit's calibration can't be downloaded again if it's ever lost.
5. **Finish the install.** Open genkigenki.github.io/smk37, click Connect, and check that it says **SMK-37 Elite** (probably `ota-SMK-37 Elite_900`). Click Install and it continues with Write, Restart, Done. Keep the cable in and the tab open while it writes.

Everything is in `steps.md`, including what to do if it can't find the keyboard, if it freezes again, or if a "WL82 UBOOT1.00" disk shows up (that also isn't a brick). Never use FM-1 files on it, and cancel any Windows prompt to format that disk.

The file is at `c:\dev\SMK37\smk37-elite-firmware-builder-workspace\iteration-1\stuck-update-mode-windows\with_skill\outputs\steps.md`. If getting it onto your phone is awkward, I can put it on a private web page with a link instead.

Two things I need from you:
- Tell me what **Connect** shows (the name it finds), or click **Copy log** if anything looks off.
- If you make the backup, tell me when the two files are in `Documents\M-Flasher\backups`. I'll check that they match and are complete before you carry on.
