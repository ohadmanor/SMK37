Deep breath. Your keyboard is almost certainly **not bricked**.

The genkigenki install page's own help lists this exact problem. On Windows, Chrome (and Edge) can freeze at "switching to update mode" while M-Vave's firmware restarts. It's a known browser bug.

The install goes Connect, Verify, Update mode, Write, Restart, Done. Yours froze **before Write**, so nothing was written to the keyboard. It's most likely just sitting in update mode waiting for the computer, which is why the screen is black. The installer also never touches your calibration or Bluetooth pairing.

**The short version:**

1. Leave the keyboard plugged in and switched on.
2. Press **Ctrl+Shift+Esc**, select **Google Chrome** and click **End task**.
3. Reopen Chrome and go to https://genkigenki.github.io/smk37/
4. Press **Connect**, then press **Install** on Snoop37 again. Check the model is **SMK-37 Elite**.
5. It should carry on from update mode. Don't touch anything until it says **Done**, which takes about a minute.

If Chrome freezes again, turn on Chrome's newer Windows MIDI. Type `chrome://flags` in the address bar, search **winrt**, set **Use Windows Runtime MIDI API** to **Enabled** and press Relaunch. Then switch the keyboard off and on and try again.

I put everything in **steps.md**, including what to do in each of these cases:
- Connect can't find the keyboard
- the screen stays black after Done
- you'd rather go back to M-Vave's own V016 firmware (this works from update mode too)
- a "WL82 UBOOT1.00" drive appears on the PC (still recoverable, but stop and ask for help)

Two "don'ts": don't keep unplugging the keyboard or try other flashing tools, and never put FM-1 firmware files on an SMK-37.

If you get stuck, press **Copy log** in the install window and post it at https://github.com/genkigenki/fm1-to-smk37/issues. Also say what you tried.

Sources:
- [genkigenki SMK-37 install page and help](https://genkigenki.github.io/smk37/)
- [genkigenki step-by-step help](https://genkigenki.github.io/smk37/help.html)
- [fm1-to-smk37: update and recovery notes](https://github.com/genkigenki/fm1-to-smk37/blob/main/docs/02-update-and-recovery.md)
- [Snoop37 SMK37.md](https://github.com/genkigenki/sloop-fm1/blob/snoop37/SMK37.md)
- [fm1-to-smk37 issue #15 (Elite recovered)](https://github.com/genkigenki/fm1-to-smk37/issues/15)
