Figured it out. None of the three files is broken, but only one is for your Elite:

- **fw-a** is Makkuro37 0.3 (a custom synth firmware) built for the **SMK-37 Pro**. Don't use it on the Elite.
- **fw-b** is ERIK37 1.3, a piano firmware for a completely different instrument, the **FM-1**. Definitely don't use this one. It lays out the flash memory differently and would likely overwrite the area where the Elite keeps its calibration and user data.
- **fw-c** is Makkuro37 0.3 built for the **SMK-37 Elite**. This is the one meant for your keyboard. Every content checksum matches, and it's a genuine Elite build, not a renamed Pro file. The only thing I couldn't check is two checksum words in the package's small outer header; the installer checks that itself before writing.

One big heads-up: **none of these is official M-Vave firmware.** They're community firmware by someone called "genkigenki", and Makkuro37 turns the keyboard into a synth. It's also an early version (0.3).

So before you flash fw-c:
1. Make sure custom firmware is what you actually want.
2. Grab the official M-Vave firmware first so you can go back.
3. Use the installer this firmware is made for, and stop if it complains about a model mismatch.
4. Don't unplug anything mid-update.

The full write-up is in report.md: how I identified each file, every checksum result, the memory-layout comparison and a pre-flash checklist. I'd also rename the files so this doesn't happen again:

- `makkuro37-0.3_SMK-37-Pro.fwsc` (fw-a)
- `erik37-1.3_FM-1.fwsc` (fw-b)
- `makkuro37-0.3_SMK-37-Elite.fwsc` (fw-c)
