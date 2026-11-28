#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify full-flash backups of an M-Vave SMK-37 (Pro / Elite / MKE-P37) before anything is installed.

  python verify_dump.py smk37-dump-1.bin smk37-dump-2.bin [--json]

A backup is trusted only when (fm1-to-smk37 docs/02, section 3):
  * every dump is exactly 1 MiB (1048576 bytes),
  * all dumps have the same SHA-256 (read twice, compare),
  * the calibration marker "trimdat" sits at 0xC1224,
and this script also checks that the calibration curves rise strictly (otherwise the stock firmware would overwrite
them with defaults), reports whether they are the stock defaults (a unit whose tuning was already lost), and that
the unit-unique ranges are not blank. Read-only: it only reads the files you pass.

Exit code: 0 trusted, 1 trusted with warnings, 2 do NOT trust (read the flash again).
"""
import argparse
import hashlib
import json
import struct
import sys

SIZE = 0x100000
TRIM = 0xC1000
MARK_AT = 0xC1224
PAD_DEF, KEY_DEF, EXTRA_DEF = (50, 550, 720, 850, 950), (5, 640, 800, 920, 980), (20, 850, 920, 980, 1010)
UNIQUE = {"BTIF (Bluetooth pairing)": (0xC0000, 0xC1000), "USRTRIM (calibration)": (0xC1000, 0xC2000),
          "key_mac (chip key, MAC)": (0xFF000, 0x100000)}
OTHER = {"header/SPL/boot config": (0x0, 0x4000), "app area": (0x4000, 0x9D000), "USR stock resources": (0xF4000, 0xFE000)}


def curves(d, off, n):
    return [struct.unpack_from("<5H", d, off + i * 10) for i in range(n)]


def rising(c):
    return all(c[i] < c[i + 1] for i in range(4))


def check(paths):
    res = {"dumps": [], "errors": [], "warnings": [], "info": []}
    datas = []
    for p in paths:
        try:
            d = open(p, "rb").read()
        except OSError as e:
            res["errors"].append(f"{p}: cannot read ({e.strerror})")
            continue
        h = hashlib.sha256(d).hexdigest()
        res["dumps"].append({"file": p, "size": len(d), "sha256": h})
        if len(d) != SIZE:
            res["errors"].append(f"{p}: {len(d)} bytes, expected {SIZE} (1 MiB)")
        datas.append(d)
    if len(paths) < 2:
        res["warnings"].append("only one dump: read the flash twice and pass both files to compare them")
    if len({x["sha256"] for x in res["dumps"]}) > 1:
        res["errors"].append("the dumps differ: a read was unreliable. Read again until two dumps match")
    if not datas or len(datas[0]) != SIZE:
        return res
    d = datas[0]
    mark = d[MARK_AT:MARK_AT + 8]
    if mark[:7] != b"trimdat":
        res["errors"].append(f"no 'trimdat' marker at 0xC1224 (found {mark!r}): not a valid SMK-37 dump, or the "
                             "calibration is already gone. Do not install anything until this is understood")
    else:
        pads, keys, extra = curves(d, TRIM + 0x8, 16), curves(d, TRIM + 0xA8, 37), curves(d, TRIM + 0x21A, 1)
        bad = [f"pad {i}" for i, c in enumerate(pads) if not rising(c)] + \
              [f"key {i}" for i, c in enumerate(keys) if not rising(c)] + (["pedal curve"] if not rising(extra[0]) else [])
        if bad:
            res["errors"].append("calibration curves not strictly rising (stock would overwrite them): " + ", ".join(bad[:8]))
        default = all(c == PAD_DEF for c in pads) and all(c == KEY_DEF for c in keys) and extra[0] == EXTRA_DEF
        if default:
            res["warnings"].append("calibration equals the stock defaults: this unit's factory tuning may already have "
                                   "been replaced (still keep the dump)")
        else:
            res["info"].append("calibration record valid and unit-specific (16 pad + 37 key curves)")
    for name, (a, b) in UNIQUE.items():
        blank = d[a:b].count(0xFF) == b - a
        if blank and a == 0xC0000:     # BTIF is empty on a unit that was never paired over Bluetooth
            res["info"].append(f"{name} 0x{a:05X}-0x{b - 1:05X}: blank (normal if never paired over Bluetooth)")
            continue
        res["info" if not blank else "warnings"].append(
            f"{name} 0x{a:05X}-0x{b - 1:05X}: " + ("blank (0xFF)" if blank else "has data"))
    for name, (a, b) in OTHER.items():
        if d[a:b].count(0xFF) == b - a:
            res["warnings"].append(f"{name} 0x{a:05X}-0x{b - 1:05X} is blank: unexpected for a working unit")
    res["info"].append("keep this dump in at least two places; 0xC0000-0xC1FFF and 0xFF000-0xFFFFF are unique to this unit")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dumps", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = check(a.dumps)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        for x in r["dumps"]:
            print(f"{x['file']}: {x['size']} bytes  sha256 {x['sha256']}")
        for k, tag in (("errors", "ERROR"), ("warnings", "WARN "), ("info", "ok   ")):
            for m in r[k]:
                print(f"{tag} {m}")
    code = 2 if r["errors"] else 1 if r["warnings"] else 0
    print({0: "VERDICT: backup trusted", 1: "VERDICT: backup trusted, read the warnings",
           2: "VERDICT: do NOT trust this backup"}[code])
    return code


if __name__ == "__main__":
    sys.exit(main())
