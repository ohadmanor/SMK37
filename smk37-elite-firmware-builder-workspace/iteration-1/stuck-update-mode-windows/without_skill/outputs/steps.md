# SMK-37 Elite: black screen after Chrome froze

## First: it's almost certainly NOT bricked

- The install page's own help lists this exact problem: on Windows, Chrome (and Edge) can freeze at **"switching to update mode"**. It's a known browser bug.
- The install goes **Connect, Verify, Update mode, Write, Restart, Done**. Yours froze **before Write**, so nothing has been written to the keyboard yet.
- The keyboard is now **waiting in update mode** for the computer. That is most likely why the screen is black.
- The installer never writes your **calibration** or **Bluetooth pairing**.

## Do NOT (yet)

- Don't unplug the keyboard or switch it off. Leave it as it is for now.
- Don't try other flashing tools or random firmware files.
- **Never** use FM-1 factory files on an SMK-37.

---

## Part 1: Close the frozen Chrome

1. On the PC, press **Ctrl + Shift + Esc** to open Task Manager.
   - If nothing opens, press **Ctrl + Alt + Del** and choose **Task Manager**.
2. Under **Processes**, click **Google Chrome**, then **End task**.
3. Make sure no "Google Chrome" line is left. If one is, end it too.

If the whole PC is frozen (the mouse won't move), hold the PC's power button for 10 seconds, then switch the PC back on. That's safe for the keyboard because nothing was written yet.

## Part 2: Finish the install

4. Open Chrome again. If it offers **Restore pages**, ignore it.
5. Go to: https://genkigenki.github.io/smk37/
6. Press **Connect**. If Chrome asks to let the site use MIDI devices, choose **Allow**.
7. On the **Snoop37** card, check the model is **SMK-37 Elite** (it's under "Flash another keyboard version"). Don't pick Pro.
8. Press **Install** on the Snoop37 card.
9. It should carry on from update mode: Verify, Update mode, Write, Restart, Done. It takes about **1 minute**.
10. **Don't touch anything until it says Done.** Don't unplug it, close the tab or press keys.
11. After **Done**, the keyboard restarts into Snoop37 and the screen comes back. **You're finished.**

If the page says the keyboard needs **V016**, first update it to V016 with M-Vave's own updater, **M-UPGRADE** (https://www.m-vave.com/download). Then do Part 2 again.

---

## If something goes differently

### A. Chrome freezes again

1. Close Chrome the same way (Part 1).
2. Open Chrome. In the address bar, type `chrome://flags` and press Enter.
3. In the search box at the top, type **winrt**.
4. Set **Use Windows Runtime MIDI API** to **Enabled**.
5. Press **Relaunch**.
6. Switch the keyboard **off**, wait 10 seconds, then switch it **on**.
7. Go back to **Part 2, step 5**.

After the restart the keyboard comes back either in update mode or on M-Vave's normal firmware. Both are fine, because nothing has been written yet.

### B. Connect doesn't find the keyboard

Try these one at a time, and press **Connect** again after each one:

1. Plug the cable straight into the PC, not into a hub. Use the same USB **data** cable you used before.
2. Close Chrome. Unplug the cable from the keyboard, wait 10 seconds and plug it back in. Then reopen the page.
3. Switch the keyboard **off**, wait 10 seconds, then switch it **on**.
4. Try a different USB port on the PC.
5. Restart Windows.

If it still isn't found, go to **"Get help"** at the bottom.

### C. It said Done, but the screen stays black

1. With the keyboard on, hold **OCTAVE−** and **OCTAVE+** together for **5 seconds**. On most firmwares from the page, this opens update mode.
2. Then press **Connect**, then either:
   - **Install** Snoop37 again, or
   - go back to M-Vave's firmware (**D**).
3. If that doesn't work, switch the keyboard off and on once or twice. After two failed starts, Snoop37 opens its own USB recovery mode. Then Connect and Install work again.

### D. I just want my keyboard back to normal (M-Vave firmware)

This also works while the keyboard is in update mode.

1. **On the PC**, download the **SMK-37 Elite V016** file:
   https://yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Elite/SMK-37%20Elite_016.fwsc
   - It must be the **Elite** file. Don't use the Pro file, and never the FM-1 file.
   - You can also get it from https://www.m-vave.com/download
2. On https://genkigenki.github.io/smk37/ scroll to **"Back to the M-Vave firmware"**.
3. Drop the file into the box and press **Install**.
4. Keep the cable in and the tab open until it says **Done**.
5. If every key then reads **"C"** and there's no sound, use the page's **Repair** section. It keeps your calibration.
6. If the wheels stop responding after Repair, run the wheel calibration in M-Vave's settings once.

### E. The PC shows a USB drive called "WL82 UBOOT1.00"

- That's the chip's own download mode. **The keyboard is not lost.**
- **Stop here.** Don't flash anything, and never use FM-1 files.
- Go to **"Get help"** below. Even an Elite on that GitHub that looked completely dead was recovered.

---

## Get help (if nothing above works)

1. In the install window, press **Copy log**. Paste it into Notepad and save it.
2. Post here:
   - https://github.com/genkigenki/fm1-to-smk37/issues
   - or https://www.reddit.com/r/MVaveFirmware/
3. Include:
   - **SMK-37 Elite**, Windows 11, Chrome
   - the firmware it was on before (probably M-Vave V016)
   - that you were installing **Snoop37** from genkigenki.github.io/smk37
   - that it **froze at "switching to update mode"** and the screen went black
   - what you tried from this list
   - the **log**
