# SMK-37 Elite stuck at "switching to update mode"

**It is not bricked.** Your keyboard is in update mode, waiting
for Chrome to send it Snoop37. Chrome on Windows has a known
freeze at exactly this step. A black screen is normal while it
waits.

The parts that matter (the boot area and your keyboard's
own key/pad/wheel calibration) are never touched by this
install, and the installer resumes from where it stopped.

Do the parts in order: **A → B → C**. D and E are only for
specific cases.

---

## Part A: Unfreeze Chrome (2 min)

Leave the keyboard plugged in and switched on.

1. On the PC press **Ctrl + Shift + Esc** (Task Manager).
2. On the **Processes** tab, click **Google Chrome** →
   **End task**. If there's more than one Chrome entry,
   end them all.
3. Open Chrome again. If it offers to restore your tabs,
   don't. We'll open the installer fresh.
4. Type this in the address bar and press Enter:

   ```
   chrome://flags/#use-winrt-midi-api
   ```

5. Set **Use Windows Runtime MIDI API** to **Enabled**.
6. Click **Relaunch** at the bottom. This setting is what
   stops the freeze.
7. Power-cycle the keyboard: slide its power switch
   **off**, wait 5 seconds, then switch it back **on**.
   (Unplugging USB isn't enough because it has a battery.)
   The screen stays black. That's fine: it comes back up
   in update mode.
8. Close anything else that uses MIDI: DAWs, MIDI
   monitors, M-Vave's app. Use a USB **data** cable plugged
   straight into the PC (no USB hub).

---

## Part B: Backup (skip if you already have one)

**Did you make a full backup (with M-Flasher or
jl-uboot-tool) before you started?**
- Yes → go to Part C.
- No → do it now. Your keyboard's factory calibration is
  unique to your unit and can't be downloaded again.
  This is a good moment for a backup because Snoop37 hasn't
  been written yet.

1. On the PC, download **M-Flasher** for Windows:
   github.com/jvitkauskas/m-flasher → **Releases**.
2. Start it and click **Yes** on the admin prompt.
   **Don't** install Zadig or any other driver.
3. Click **Download mode**. The screen stays black and
   Windows shows a USB disk called **WL82 UBOOT1.00**.
   That's expected.
   **Important:** if Windows offers to format that disk,
   click **Cancel**. Never format it.
4. Click **Backup** and wait until it says it's done.
5. Click **Backup** a second time so we have two copies
   to compare.
6. The files are in **Documents\M-Flasher\backups**.
   Tell me (Claude) when they're there and I'll check
   both files.
7. Copy that folder to a second place too (USB stick or
   cloud).
8. Power-cycle the keyboard (switch off, 5 s, on). It
   goes back to update mode with a black screen. That's expected.

**If M-Flasher can't find the keyboard at step 3:** don't
fight it. Close M-Flasher, power-cycle the keyboard, do
Part C, then make the backup in Part D.

---

## Part C: Finish the Snoop37 install

1. In Chrome, open **genkigenki.github.io/smk37** and go
   to Snoop37's install, same as before.
2. Click **Connect**. If Chrome asks to let the site
   control MIDI devices, click **Allow**.
3. Check what it found. It should say **SMK-37 Elite**.
   In update mode the name starts with `ota-`, for example
   `ota-SMK-37 Elite_900`.
   - It says **Pro** or **FM-1** anywhere → **stop**.
     Click **Copy log** and send it to me.
   - It finds nothing → go to Part E.
4. Click **Install**. It carries on:
   **Write → Restart → Done**.
5. While it writes, keep the cable in and the tab open,
   and don't touch the keyboard or open other MIDI apps.
6. **Done** → Snoop37 starts on the screen. You're fixed.

Note: on its first start, Snoop37 clears M-Vave's saved
settings and presets. Your calibration and Bluetooth
pairing are not touched.

**If Chrome freezes again:** repeat Part A steps 1–3
(check the flag still says Enabled), power-cycle the
keyboard, then repeat Part C. It resumes every time.

---

## Part D: Backup after the install (only if Part B didn't work)

1. Snoop37 is running with the sequencer stopped.
2. Hold **OCTAVE−** and **OCTAVE+** together for
   **5 seconds**. The keyboard goes to download mode: black
   screen, and a USB disk **WL82 UBOOT1.00** appears.
   (Cancel any format prompt.)
3. In M-Flasher, click **Backup** twice, tell me so I can
   check both files, then copy the folder somewhere else.
4. Power-cycle the keyboard and Snoop37 starts again.

---

## Part E: If what you see doesn't match

**Connect finds nothing**
- Use a data cable (not a charge-only one), plugged straight
  into the PC, and try another USB port.
- Close DAWs and MIDI apps, then power-cycle the keyboard.
- On the hub, try **Search all MIDI ports**.

**Screen comes back normal and Connect shows
`SMK-37 Elite_016`**
- That's the M-Vave firmware, so the switch never
  happened. Nothing is wrong. Click **Install** again.
  With the flag on, it should go through.

**Windows shows a disk "WL82 UBOOT1.00", screen black,
and you didn't ask for download mode**
- This is the chip's download mode, and the keyboard is
  **not** bricked.
- Power-cycle once. If it comes back to that disk every
  time, stop there and tell me. M-Flasher can install
  from this mode, and we'll pick the right file together.

**Snoop37 installed, but the screen stays dark or keeps
restarting**
- Hold **OCTAVE−** + **OCTAVE+** for 5 s to get to
  update mode, then run Part C again.
- After 2 failed starts it also opens a recovery screen
  by itself.

**Black screen and nothing at all on USB, even after a
power-cycle and another cable**
- This is rare. Don't experiment. Tell me, or ask in
  r/MVaveFirmware or at
  github.com/genkigenki/fm1-to-smk37/issues and say
  what you did last.

**Anything else**
- Click **Copy log** in the install window and paste it
  to me.

---

## Don't

- Don't use **FM-1** files, FM-1 factory images or a
  Pro package. FM-1 files can erase the calibration.
- Don't install Zadig or WinUSB drivers.
- Don't format the WL82 UBOOT disk.
- Don't switch off or unplug **while it's writing**
  (Part C, steps 4–6). Before that point, it's safe.

---

## Rather go back to the M-Vave firmware?

That's possible at any time, using M-Vave's official
`SMK-37 Elite_016.fwsc` with M-UPGRADE or the hub's "Back
to the M-Vave firmware". Ask me first and I'll walk you
through it.
