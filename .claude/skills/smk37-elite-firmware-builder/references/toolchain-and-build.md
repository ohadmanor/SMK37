# Toolchain setup and building

Everything compiles with JieLi's Linux toolchain (clang 4.0.1 fork targeting pi32v2). On Windows that means
**WSL2**, not Git Bash, not native Windows. macOS / ARM hosts: the skeletons' `build.sh` falls back to Docker
(`debian:bookworm-slim`, `--platform linux/amd64`, `JIELI_DOCKER=1`).

## Contents
1. Windows: install WSL2 · 2. Inside WSL: packages, toolchain, SDK · 3. Clone correctly · 4. Build commands per
skeleton · 5. Build order and the model matrix · 6. Build-time checks you will hit · 7. Tests, simulator,
emulator · 8. Getting packages to Windows · 9. CI template · 10. Troubleshooting

## 1. Windows: install WSL2 (the owner runs this; it needs admin and a reboot)

```powershell
wsl --install -d Ubuntu-24.04      # elevated PowerShell; reboot when asked; then create the Linux user
wsl -l -v                          # must show VERSION 2
```
If virtualization is off in the BIOS/UEFI, WSL2 fails to start: the owner must enable it (Intel VT-x / AMD-V).
Work in the Linux filesystem (`~/src/...`), not under `/mnt/c` (slow, and CRLF/permission trouble). Run builds as
`wsl -d Ubuntu-24.04 -- bash -lc 'cd ~/src/myfw && MODEL=elite sh build.sh'`, or put longer command sequences in
a script and run `wsl bash script.sh` — Git Bash mangles `$` in commands passed on to WSL.

## 2. Inside WSL: packages, toolchain, SDK

`scripts/setup_wsl_toolchain.sh` does all of this idempotently (`--check` only reports). By hand:

```sh
sudo apt update && sudo apt install -y build-essential git curl xz-utils python3 python3-venv python3-pip libraqm0
# JieLi toolchain -> ~/.jieli/toolchain/{pi32v2,common}  (every skeleton ships tools/get_toolchain.sh doing this)
mkdir -p ~/.jieli && curl -fL --retry 3 https://pkgman.jieliapp.com/s/linux-toolchain | tar -xJ -C ~/.jieli
ln -sfn "$(ls -d ~/.jieli/jieli-linux-toolchains-* | tail -1)" ~/.jieli/toolchain
~/.jieli/toolchain/pi32v2/bin/clang --version          # clang 4.0.1 ...
# AC79 SDK: only cpu/wl82/tools is used (uboot.boot, cfg_tool.bin, cfg/eq_cfg_hw.bin; Apache-2.0, never commit)
git clone --depth 1 --filter=blob:none --sparse --branch AC79NN_SDK_V1.2.1_2023-12-13 \
    https://gitee.com/Jieli-Tech/fw-AC79_AIoT_SDK.git ~/fw-AC79_AIoT_SDK      # gitee only (no GitHub mirror); flaky: retry
# gitee unreachable? BB-37 (github.com/TexasRADIO/smk37-elite-firmware) vendors the same three files under
# board/vendor/tools/sdk/cpu/wl82/tools — copy them to ~/fw-AC79_AIoT_SDK/cpu/wl82/tools and check the hashes below
git -C ~/fw-AC79_AIoT_SDK sparse-checkout set cpu/wl82/tools
# Python: Pillow with raqm (distro Pillow is often too old; Felucca 1.8.x fonts need ImageFont.Layout.RAQM)
python3 -m venv ~/.venv-fw && ~/.venv-fw/bin/pip install Pillow fonttools
~/.venv-fw/bin/python -c "from PIL import features; print(features.check('raqm'))"   # True
```
Expected SDK file hashes (build.py only warns on mismatch): `uboot.boot` 4e3b4c22…6ded4, `cfg_tool.bin`
27657995…10d1b, `cfg/eq_cfg_hw.bin` 41167491…a7d.

Environment (defaults shown): `JIELI_TOOLCHAIN=~/.jieli/toolchain` (the directory that **contains** `pi32v2/`,
else "no toolchain"), `AC79_SDK=~/fw-AC79_AIoT_SDK`, `PYTHON=python3` (point it at `~/.venv-fw/bin/python` or
activate the venv). Extra tools only when needed: `node` inside WSL (web tests), emsdk (`~/emsdk`, simulators),
`mido python-rtmidi` (the CLI installer — run that on Windows, where the USB device is).

## 3. Clone correctly

```sh
git clone -c core.autocrlf=false https://github.com/<owner>/<repo>.git     # option AFTER clone, so it is stored
git config --local core.autocrlf                                            # must print false
git clone --recurse-submodules ...                                          # fm1-base apps (erik37) and Felucca >= 1.7
```
CRLF breaks patches, shell scripts and byte-identity. Keep each file's own line endings (`.gitattributes`:
`*.sh` LF, `*.bat/*.ps1` CRLF).

## 4. Build commands per skeleton

| Skeleton | Elite build | All models | Output |
|---|---|---|---|
| SLOOP-layer single-unit (Makkuro37, Vector37, noterush37) | `MODEL=elite sh build.sh` | `sh build.sh && MODEL=elite sh build.sh && MODEL=mke sh build.sh` | `build/<name>.fwsc`, `build/<name>-elite.fwsc`, `-mke` |
| …release | `sh build.sh --release 0.3 --model elite` | | `build/<name>-elite-0.3.fwsc`, identity `SMK-37 Elite_703` |
| SLOOP / Felucca-layer ports | `BOARD=smk37 MODEL=elite sh build.sh` | pro / elite / mke, then FM-1 last | `build/<stem>-smk37-elite.fwsc` |
| …bring-up console build | `BOARD=smk37 MODEL=elite FELUCCA_CDC=1 FELUCCA_CDC_ON=1 sh build.sh` | | console on from boot |
| fm1-base apps (erik37, smk37-repair) | `BOARD=smk37 MODEL=elite python3 base/tools/build.py app` | `./build.sh` (loops pro/elite/mke + FM-1 + host) | `app/build/smk37-elite/*.fwsc`, collected into `build/<app>/` + SHA256SUMS |
| …host simulator / web emulator | `python3 base/tools/build.py app --host` / `--web` | | `app/build/<board>/host/…`, `app/build/emu/` |
| Speak37 (Felucca tree) | `BOARD=smk37 sh build.sh --model elite` | | `build/speak37-elite.fwsc` |
| BB-37 (own build) | `python3 board/build.py --toolchain $TC --model elite --build-number N --out DIR …` then `board/verify.py DIR` | | `DIR/elite-review.fwsc` |

`scripts/build_all_models.sh` (run inside WSL at the repo root) builds pro, elite and mke, copies each package out
right after its build, writes SHA256SUMS and runs `fwsc_check.py` on each with the right expected model.

Useful flags (Felucca/SLOOP family): `FELUCCA_DATA_FAMILY` (store owner tag), `FELUCCA_DATA_UNTAGGED_OK`,
`FELUCCA_CDC` (USB serial console, default 0 since SLOOP 2.7), `FELUCCA_CDC_ON`, `FELUCCA_UAC` (USB audio),
`FELUCCA_UART` (**must stay 0 on the SMK**), `--release X.Y`, `LCD_BAUD` (Vector37; 4 = 12 MHz default).

## 5. Build order and the model matrix

- Many skeletons share `build/` intermediates between boards/models: **copy each package out immediately after
  its build**, and build the FM-1 target last when the tests expect FM-1 binaries.
- Build all three models from the start (Elite first for an Elite owner). Each reports its own model so M-UPGRADE
  can restore that model's factory firmware.
- If the repo also has an FM-1 target that must stay identical to upstream (ports, develop-for-both): record
  `sha256sum build/<app>.bin build/<app>.fwsc build/loader/ota.bin` before changes and `sha256sum -c` after every
  area. Builds embed `__DATE__` (JieLi clang ignores `SOURCE_DATE_EPOCH`): compare on the same day or rebuild the
  baseline (`git worktree add ../base <commit>`). Publish the exact released `.fwsc`, not a later rebuild.

## 6. Build-time checks you will hit (skeleton A / Felucca `build.py check()` + `mmio_check()`)

| Check | Limit / rule | When it fails |
|---|---|---|
| App image | ≤ app slot (0x97400 = 619,520 B on the SLOOP-lineage SMK packer) | shrink tables/samples; `FELUCCA_LOGO_TEXT=1` saves 4.6 KB in SLOOP |
| `.data + .bss` | ≤ 96 KiB at 0x01C08000 | move big buffers to `.pool` |
| `.pool` (NOLOAD, 0x54000 = 344 KiB) | ≥ 8 KiB spare | canvas size (`240*48` instead of `240*124`), delay lengths |
| `.ram_text` | no `call` inside (runs with flash off) | keep RAM code leaf-only |
| ROM | no reference to 0xFFC00000-0xFFCFFFFF | `-32767<<7` style constants can land there |
| `_start` | at 0x02000120; image starts `04818000` | linker script |
| MMIO | no volatile pointer casts, SFR literals, inline asm (only empty barriers) or HAL register macros outside `firmware/hal/` | move register access into a `hal/*.h` helper |
| Loader | image ≤ 0x14000, all sections in RAM | |
| fm1-base | no `double` | fixed point |

Also: no 64-bit division (no libgcc); single-precision FPU exists (`-mcpu=r3 -mfprev1 -ffp-contract=off`, used by
X0X/BB-37) but most skeletons are integer-only — choose deliberately. Compile `usb.c` at `-Os` (OberVave's `-O2`
broke USB MIDI and updates). Put hot 32x32→64 multiplies in `noinline` helpers (felucca-bsp `docs/CPU.md`:
register corruption next to 16-bit loads at 360 MHz).

## 7. Tests, simulator, emulator

- `sh tests/run_tests.sh` after a build (needs host `cc`, Pillow, `AC79_SDK`): engine renders to WAV, screens to
  PPM/PNG (golden hashes in Vector37: `tests/golden.py --update`), board tests built with `-DBOARD_SMK37=1`
  (`smk_flash_test`, `owner_test`, `storage_test`, `ota_test` with `-DT_MODEL=1` = Elite / `=2` = MKE, `ldr_test`).
  Output `ok` / `FAIL name (build/host/name.log)`; big suites: `grep -n "FAIL\|OVER BUDGET"`.
- glibc host tests failing on `clock_gettime` with `-std=c99`: `CC='cc -D_DEFAULT_SOURCE' sh tests/run_tests.sh`.
- CPU budgets are static instruction counts from `build/<name>.dis` (`target_budget.py`, `OVER BUDGET`,
  `BUDGET_UPDATE=1` to rebaseline).
- Simulators: `sh web/sim/build.sh` (emcc from `~/emsdk`; `-sSTANDALONE_WASM`), then
  `python3 -m http.server -d build/sim 8738` and open it in a Windows browser (WSL forwards localhost);
  headless: `node web/sim/sim_test.mjs build/sim/sim.wasm out.ppm`. Felucca/X0X: `sh web/emu/build.sh` (run with
  `sh`; not executable in a fresh clone). Run node/web tests inside WSL (Windows node breaks on drive letters).

## 8. Getting packages to Windows (for the owner to install)

```sh
mkdir -p /mnt/c/Users/<user>/Desktop/smk37 && cp dist/*.fwsc dist/SHA256SUMS /mnt/c/Users/<user>/Desktop/smk37/
explorer.exe .     # opens the current WSL folder in Windows Explorer
```
Hand over: the path, the SHA-256, the identity (`fwsc_check.py` output) and what changed. Installing is the owner's
step (web installer in Chrome/Edge, or `python tools/fm1_install.py` on Windows with `pip install mido python-rtmidi`).

## 9. CI template (GitHub Actions, from MiloMeowzers/sloop-smk37 `smk37-build.yml`)

ubuntu-22.04 · env `JIELI_TOOLCHAIN=/home/runner/.jieli/toolchain`, `AC79_SDK=/home/runner/fw-AC79_AIoT_SDK` ·
apt `libraqm0`, venv Pillow + fonttools (assert raqm) · cache `~/.jieli` + SDK (key `jieli-<SDK_TAG>-v1`) ·
`sh tools/get_toolchain.sh`, sparse SDK clone with retries · (ports) build the upstream FM-1 baseline and record
hashes + failing tests · `BOARD=smk37 MODEL=$m sh build.sh` for pro/elite/mke, copy each package · FM-1 build must
be byte-identical · `tests/run_tests.sh`: only *new* failures fail the job (`comm -13`) · upload artifacts; on a tag:
release builds, SHA256SUMS, optionally `actions/attest-build-provenance` (OberVave: hub shows "Built from source").

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| "no toolchain" / clang not found | `JIELI_TOOLCHAIN` must be the dir containing `pi32v2/` |
| `uboot.boot` missing | SDK sparse checkout of `cpu/wl82/tools`, `AC79_SDK` path |
| `ImageFont has no attribute 'Layout'` | Pillow with raqm in a venv (section 2) |
| patches don't apply, odd hashes | CRLF: re-clone with `-c core.autocrlf=false` |
| `$VAR` empty in WSL commands from Git Bash | run inside WSL / via `wsl bash script.sh` |
| `Permission denied` on `web/emu/build.sh` | `sh web/emu/build.sh` |
| link overflows the slot | see section 6; check `build/<name>.dis` for the biggest symbols |
| tests fail only after an SMK build | shared intermediates: build the FM-1 last, then test |
| heredoc-written C test got real NUL/newline bytes | `grep -P '[\x00-\x08]'` generated sources before committing |
| Docker required error on WSL | you're not on Linux x86-64 (check `uname -m`), or set `JIELI_DOCKER=0` |
