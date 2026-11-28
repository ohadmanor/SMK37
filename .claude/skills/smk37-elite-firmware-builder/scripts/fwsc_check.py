#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Package parsing ported from Felucca / SLOOP tools/fm1_install.py and web/fm1pkg.js
# (Leo Kuroshita @kurogedelic / Hügelton Instruments; SMK-37 parts by genkigenki). Read-only: never talks to a device.
"""Inspect M-Vave FM-1 / SMK-37 firmware packages (.fwsc) without touching any hardware.

  python fwsc_check.py PACKAGE.fwsc [MORE.fwsc ...] [--expect-model "SMK-37 Elite"] [--json]

For each package it prints: size and SHA-256 (and whether it is a known M-Vave stock file), the interleave block
count (20 or 36), the package identity ("SMK-37 Elite_901"), model and version class (stock 0xx / custom 7xx-9xx),
whether it carries the Felucca update loader, the UFW file list with CRC checks of flash.bin and ota.bin, and the
board the package is laid out for (smk / fm1) from flash.bin's length and its region table.

--expect-model checks the package against the keyboard it is meant for:
  OK    same model name
  WARN  another model of the same SMK-37 keyboard (Pro / Elite / MKE-P37 / Starrykey): it would install, but the
        keyboard then reports that other model and M-Vave's updater only takes that model's factory firmware
  FAIL  FM-1 vs SMK-37, a package laid out for the other board, or a damaged package

Exit code: 0 all OK, 1 a warning, 2 a failure or unreadable package.
"""
import argparse
import hashlib
import json
import re
import sys

BLOCKS, BLK, KEEP, MAX_BLOCKS = 20, 0x30, 0x2F, 64
LOADER_MARK = b"FELUCCA-LOADER-1"
CHIP_KEY = 0x980F
LAYOUT = {"smk": (0x9D000, 0xC0000, (0xF4000, 0xA000)), "fm1": (0x93000, 0xE9000, (0xEA000, 0x12000))}
SMK_FAMILY = re.compile(r"SMK-37[ +].*|MKE-P37|STARRYKEY-37.*", re.I)
UFW_TYPES = {0: "flash.bin", 100: "ota.bin", 50: "USR", 52: "isd_config.ini"}

# Official M-Vave packages known to the Felucca/SLOOP installers (web/fm1pkg.js). Never redistribute these files.
KNOWN_STOCK = {
    "db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a": "FM-1 V015 (official)",
    "2d98ce72530e71d617384963423820536f094501299e2cfec0a8d3c3fb6bcfb0": "SMK-37 Pro V016 (official)",
    "f7f1831cd7c9ad8b4831b6e71ea0bdbcdff9ae4c4077276b3c965511bf4d4fff": "SMK-37 Pro V015 (official)",
    "b2ee38abfef3ae922e4eecdb8a551e14345300ae6f270265feacd33b6ef99cb6": "SMK-37 Elite V016 (official)",
    "6cb061bda6fc4a285a1a1014e4fc30782278fa62bdc3add75d14b29d4d76253e": "SMK-37 Elite V015 (official)",
    "4306ae5b765ab9afb790edf6d02fa75e872897dbd319049e3956ddd283a51429": "MKE-P37 V016 (official)",
    "280ee7aae59a17c38bc2e854802c7d08f076e51afff13eb5315ad3748476491f": "MKE-P37 V015 (official)",
    "3cd57cdd90ee60501c549b9dde53503ef468122e2f34dc110876eefdaf9be3b3": "Starrykey 37 Play V016 (official)",
    "3ef5d835e88324a925593e1e6959106e16abeabbabf824263803bb236b09224b": "Starrykey 37 Play V015 (official)",
}


def crc16(data, crc=0):
    """CRC-16/XMODEM, as the package and the device use"""
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def jl_dec(b):
    """JieLi ENC stream cipher (its own inverse)"""
    out, key = bytearray(b), 0xFFFF
    for i in range(len(out)):
        out[i] ^= key & 0xFF
        key = ((key << 1) ^ (0x1021 if key & 0x8000 else 0)) & 0xFFFF
    return bytes(out)


def sfc(data, base, key=CHIP_KEY):
    """JieLi SFC cipher of the app area (32-byte blocks, its own inverse)"""
    out = bytearray(data)
    for i in range(0, len(out), 32):
        k = (key ^ ((base + i) >> 2)) & 0xFFFF
        for j in range(i, min(i + 32, len(out))):
            out[j] ^= k & 0xFF
            k = ((k << 1) ^ (0x1021 if k & 0x8000 else 0)) & 0xFFFF
    return bytes(out)


def rd(b, o, n):
    return int.from_bytes(b[o:o + n], "little")


def _id_char(m, i):
    c = (m - i - 1) & 0xFF
    return 0x20 <= c < 0x7F


def _marker(raw, k):
    return raw[k * BLK + KEEP] if (k + 1) * BLK <= len(raw) else None


def identity_blocks(raw):
    n = BLOCKS
    while n < MAX_BLOCKS and (m := _marker(raw, n)) is not None and m != 0x7D and _id_char(m, n):
        n += 1
    return n if n > BLOCKS and _marker(raw, n) == 0x7D else BLOCKS


def block_count(raw):
    n = identity_blocks(raw)
    while n < MAX_BLOCKS and (n + 1) * BLK <= len(raw) and raw[n * BLK + KEEP] == 0x7D:
        n += 1
    return n


def logical_image(raw, blocks):
    out = bytearray()
    for i in range(blocks):
        out += raw[i * BLK:i * BLK + KEEP]
    return bytes(out + raw[blocks * BLK:])


def ufw_files(image):
    """[(type, name, offset, size, stored_crc, crc_ok_or_None, usr_target, usr_size)] or raises ValueError"""
    if len(image) < 0x40:
        raise ValueError("too short")
    hdr = jl_dec(image[:0x40])
    if crc16(hdr[2:0x40]) != rd(hdr, 0, 2):
        raise ValueError("header CRC")
    count = rd(hdr, 8, 2)
    if not 1 <= count <= 8 or len(image) < 0x40 + 0x50 * count:
        raise ValueError("file list")
    lst = image[0x40:0x40 + 0x50 * count]
    if crc16(lst) != rd(hdr, 2, 2):
        raise ValueError("file list CRC")
    files = []
    for i in range(count):
        e = jl_dec(lst[i * 0x50:(i + 1) * 0x50])
        typ, dcrc, off, size = rd(e, 0, 2), rd(e, 4, 2), rd(e, 8, 4), rd(e, 12, 4)
        name = e[0x40:0x50].split(b"\0")[0].decode("ascii", "replace") or UFW_TYPES.get(typ, f"type {typ}")
        if off + size > len(image):
            raise ValueError(f"{name}: cut short")
        # only flash.bin (0) and ota.bin (100) carry the CRC of their served bytes; stock packages' other
        # entries store a CRC of something else, so they are checked for bounds only
        ok = (crc16(image[off:off + size]) == dcrc) if typ in (0, 100) else None
        files.append((typ, name, off, size, dcrc, ok, rd(e, 0x1C, 4), rd(e, 0x20, 4)))
    return files


def damage(image):
    try:
        files = ufw_files(image)
    except ValueError as e:
        return str(e)
    bad = [f[1] for f in files if f[5] is False]
    return f"{', '.join(bad)}: CRC" if bad else None


def deinterleave(raw):
    n = block_count(raw)
    image = logical_image(raw, n)
    if n != BLOCKS and damage(image):
        alt = logical_image(raw, BLOCKS)
        if not damage(alt):
            return alt, BLOCKS
    return image, n


def product_of(raw):
    if len(raw) < BLOCKS * BLK:
        raise ValueError("too short to be a .fwsc package")
    ib = identity_blocks(raw)
    n = BLOCKS if ib == BLOCKS else min(ib, deinterleave(raw)[1])
    return "".join(chr((m - i - 1) & 0xFF) for i in range(n) if (m := raw[i * BLK + KEEP]) != 0x7D)


def region_table(flash):
    if len(flash) < 0x4120:
        return {}
    t, out = sfc(flash[0x4060:0x4120], 0x60), {}
    for r in range(0, 0xC0, 32):
        name = bytearray()
        for c in t[r + 16:r + 32]:
            if not 0x20 < c < 0x7F:
                break
            name.append(c)
        if name:
            out[name.decode()] = (rd(t, r + 4, 4), rd(t, r + 8, 4))
    return out


def package_board(image, files):
    fl = next((f for f in files if f[0] == 0), None)
    if not fl:
        return None, {}
    rt = region_table(image[fl[2]:fl[2] + fl[3]])
    usr = [(f[6], f[7]) for f in files if f[0] == 50]
    s_len, s_btif, s_usr = LAYOUT["smk"]
    f_len, f_btif, f_usr = LAYOUT["fm1"]
    if fl[3] == s_len and rt.get("BTIF", (0,))[0] == s_btif and rt.get("USR") == s_usr and all(u == s_usr for u in usr):
        return "smk", rt
    if fl[3] == f_len or rt.get("BTIF", (0,))[0] == f_btif or rt.get("USR", (0,))[0] == f_usr[0] or \
            any(u[0] == f_usr[0] for u in usr):
        return "fm1", rt
    return None, rt


def model_of(identity):
    m = identity.split("_")[0]
    return m[4:] if m.lower().startswith("ota-") else m


def version_class(version):
    if not version.isdigit():
        return "unknown"
    v = int(version)
    if v <= 99:
        return "stock (M-Vave)"
    if 700 <= v <= 999:
        return "custom (community 7xx-9xx)"
    return "other"


def inspect(path, expect=None):
    r = {"file": path, "verdict": "OK", "notes": []}
    try:
        raw = open(path, "rb").read()
    except OSError as e:
        return {"file": path, "verdict": "FAIL", "notes": [f"cannot read: {e.strerror}"]}
    r["size"] = len(raw)
    r["sha256"] = hashlib.sha256(raw).hexdigest()
    r["known_stock"] = KNOWN_STOCK.get(r["sha256"])
    try:
        r["identity"] = product_of(raw)
    except ValueError as e:
        r.update(verdict="FAIL")
        r["notes"].append(str(e))
        return r
    image, blocks = deinterleave(raw)
    r["blocks"] = blocks
    m = re.fullmatch(r"([^_]+)_(\d+)", r["identity"])
    r["model"], r["version"] = (m[1], m[2]) if m else (r["identity"], "")
    r["version_class"] = version_class(r["version"])
    r["felucca_loader"] = LOADER_MARK in raw
    bad = damage(image)
    if bad:
        r["verdict"] = "FAIL"
        r["notes"].append(f"damaged package: {bad} (download or build it again)")
        files = []
    else:
        files = ufw_files(image)
    r["files"] = [{"type": f[0], "name": f[1], "offset": f[2], "size": f[3],
                   "crc_ok": f[5]} for f in files]
    board, rt = package_board(image, files) if files else (None, {})
    r["board"] = board or "unknown"
    r["region_table"] = {k: [hex(a), hex(s)] for k, (a, s) in rt.items()}
    smk_model = bool(SMK_FAMILY.fullmatch(r["model"]))
    if board == "fm1" and smk_model:
        r["verdict"] = "FAIL"
        r["notes"].append("identity says SMK-37 but the layout is the FM-1's: never install this")
    if board == "smk" and r["model"].upper().startswith("FM-1"):
        r["verdict"] = "FAIL"
        r["notes"].append("identity says FM-1 but the layout is the SMK-37's")
    if not r["felucca_loader"] and r["version_class"].startswith("custom"):
        r["notes"].append("custom version number but no Felucca update loader marker (another installer family?)")
    if expect:
        em, pm = expect.strip(), r["model"]
        if pm.lower() == em.lower():
            pass
        elif SMK_FAMILY.fullmatch(pm) and SMK_FAMILY.fullmatch(em):
            if r["verdict"] == "OK":
                r["verdict"] = "WARN"
            r["notes"].append(f"package is for {pm}, keyboard is {em}: it installs (same hardware), but the keyboard "
                              f"will then report {pm} and M-Vave's updater will only accept {pm} factory firmware. "
                              f"Build/pick the {em} package instead (MODEL=elite for SMK-37 Elite).")
        else:
            r["verdict"] = "FAIL"
            r["notes"].append(f"package is for {pm}, keyboard is {em}: different hardware, never install")
        if board == "fm1" and SMK_FAMILY.fullmatch(em):
            r["verdict"] = "FAIL"
            r["notes"].append("FM-1 layout on an SMK-37 erases BTIF/USRTRIM calibration and the USR area: never install")
    return r


def show(r):
    print(f"== {r['file']}")
    for k in ("size", "sha256", "known_stock", "blocks", "identity", "model", "version", "version_class",
              "felucca_loader", "board"):
        if r.get(k) not in (None, ""):
            print(f"  {k:15} {r[k]}")
    if r.get("region_table"):
        print("  region table   " + ", ".join(f"{k} {a}/{s}" for k, (a, s) in r["region_table"].items()))
    for f in r.get("files", []):
        crc = {True: "crc ok", False: "CRC BAD", None: "bounds ok"}[f["crc_ok"]]
        print(f"  file           {f['name']:<16} type {f['type']:<4} off {f['offset']:#08x} size {f['size']:#08x}  {crc}")
    for n in r["notes"]:
        print(f"  note           {n}")
    print(f"  verdict        {r['verdict']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("packages", nargs="+", help=".fwsc files")
    ap.add_argument("--expect-model", metavar="MODEL", help='the keyboard\'s model, e.g. "SMK-37 Elite"')
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args(argv)
    results = [inspect(p, a.expect_model) for p in a.packages]
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            show(r)
    worst = max(({"OK": 0, "WARN": 1, "FAIL": 2}[r["verdict"]] for r in results), default=0)
    return worst


if __name__ == "__main__":
    sys.exit(main())
