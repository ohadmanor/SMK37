# Firmware catalog (from genkigenki.github.io/smk37, snapshot 2026-11-28)

Use this to answer "what exists", to pick a template or base for a new firmware, and to find the right package for
an SMK-37 Elite. Versions move fast: check the repo's latest release before quoting one. The hub installs most of
these from the browser (Chrome/Edge, WebMIDI): https://genkigenki.github.io/smk37/

Package naming seen in releases: `<name>.fwsc` (Pro), `<name>-elite.fwsc`, `<name>-mke.fwsc`, `<name>-fm1.fwsc`; the
kit's convention for ports is `<project>-smk37.fwsc`, `<project>-smk37-elite.fwsc`, `<project>-smk37-mke.fwsc`.
Always run `scripts/fwsc_check.py --expect-model "SMK-37 Elite"` on a package before handing it to an Elite owner.

## 1. Originals for the SMK-37 (genkigenki) — best templates for a new firmware

| Firmware | Repo | What | Notes |
|---|---|---|---|
| Makkuro37 | github.com/genkigenki/Makkuro37 | microtonal drone synth: pads gate 8 voices, CHAOS pad, 96 presets, tunings (just, Pythagorean, 24-TET, maqam, gamelan) | v0.3; release assets `makkuro37-0.3.fwsc`, `makkuro37-elite-0.3.fwsc` (identity `SMK-37 Elite_703`), `makkuro37-mke-0.3.fwsc`, SHA256SUMS; simulator on the hub `makkuro37-sim/` |
| Vector37 | github.com/genkigenki/Vector37 | orbiting overtone synth, 4 "planets", 32 scenes, USER bank, TRS MIDI out, PAD LIGHT, ~60 fps screen | v0.3.2; also an FM-1 build (hold EDIT: lowest 16 keys are pads); simulator `vector37-sim/`; video youtu.be/gr2IwKLuwZo |
| Speak37 | github.com/genkigenki/Speak37 | talking synth (keys speak words at pitch, chords in harmony), 808 with 16 grooves, MOPE robot | v1.0; SMK + FM-1; simulator `speak37-sim/`; video youtu.be/JkLWlMOAvNA |
| Erik37 | github.com/genkigenki/erik37 | sampled grand piano (Salamander V3, CC BY 3.0): velocity layers, dampers, 3 pedals, string resonance, 4 rooms, pad layer | v1.3; assets `erik37.fwsc`, `erik37-elite.fwsc`, `erik37-mke.fwsc`, `erik37-fm1.fwsc`; video youtu.be/5yUCB1-OJNE |

## 2. Community firmwares made for the SMK-37

| Firmware | Author · license | Links | Notes |
|---|---|---|---|
| BB–37 | Big Beat Studio (TexasRADIO) · GPL-3.0 | site thebigbeat.app/elite · src github.com/TexasRADIO/smk37-elite-firmware · install thebigbeat.app/elite/install/ | a 101, a 303 and an 808, sequencer, "the Band" on the pads. Release `build-856`: `BB-37-Elite-856.fwsc` (identity `SMK-37 Elite_3737856`, own version scheme), `BB-37-Pro-856.fwsc`, `BB-37-MKE-P37-856.fwsc`, SHA256SUMS, GUIDE.md, QUALIFICATION.md, RELEASE.json |
| SLOOP SMK-37 Multichannel | MiloMeowzers · GPL-3.0 | src github.com/MiloMeowzers/sloop-smk37 · release v2.8.1-smk37.1 · install milomeowzers.github.io/sloop-smk37/ | SLOOP with six USB audio stems to the DAW, punch-in on each, seq FX, DAW mode |
| Mewcoder | MiloMeowzers · GPL-3.0 | branch `mewcoder` of sloop-smk37 · release mewcoder-v0.1 · install milomeowzers.github.io/sloop-smk37/mewcoder/ | 20-channel vocoder after the VSM201 on SLOOP 2.8.4; "SMK-37 Elite package" |
| NOTE RUSH 37 | ueinegoms · GPL-3.0 | github.com/ueinegoms/noterush37 · install ueinegoms.github.io/noterush37/ | note-reading game built on Vector37; screens in Brazilian Portuguese |
| PP37 | Fabio Ribeiro (Music Place) · MPL-2.0 | musicplace.com.br/pp37 | Erik37 + a recorded pad layer, presets, USB MIDI controller mode; tested on a Pro |

## 3. FM-1 firmwares ported to the SMK-37 (via the fm1-to-smk37 kit)

| Firmware | Original | SMK-37 port |
|---|---|---|
| Snoop37 = SLOOP for the SMK-37 (reference port) | github.com/isod89/sloop-fm1 | github.com/genkigenki/sloop-fm1 branches `smk37` (layer, PR isod89/sloop-fm1#112), `snoop37-2.8.5` (Snoop37 look, PR #130) |
| X0X | github.com/charlesvestal/fm1-x0x | github.com/genkigenki/fm1-x0x (PR charlesvestal/fm1-x0x#13) |
| FoMni | github.com/charlesvestal/fm1-fomni | github.com/genkigenki/fm1-fomni (PR #2) |
| MAKU | github.com/okumurari2/maku | github.com/genkigenki/MAKU37 · genkigenki/Felucca `maku-smk37-2` (PR okumurari2/maku#4) |
| Rainbow mode (kids' toy) | github.com/joshbartlettband-web/felucca-rainbow | github.com/genkigenki/RAINBOW37 · Felucca `rainbow-smk37` |
| GHOULBOX | github.com/jasonpersinger/ghoulbox-fm1-dungeon-synth | genkigenki/Felucca `ghoulbox-smk37` |
| ChoralRoot | github.com/Quixotic7/ChoralRootFM1 | genkigenki/ChoralRootFM1 `smk37-stock-mapping`; author's own SMK build v0.29-smk37 (pre-release) |
| ORBIT | github.com/dspaudio/orbit | genkigenki/orbit `smk37` |
| AMB-1 | github.com/charlesvestal/fm1-amb | genkigenki/fm1-amb `smk37` |
| Polly | github.com/charlesvestal/fm1-polly | genkigenki/fm1-polly `smk37` |
| winampFM | github.com/hericdk/winampFM | genkigenki/winampFM `smk37` |
| DUB-1 | github.com/sbegueria/fm1-dub | genkigenki/fm1-dub `smk37` |
| Ketch (tracker) | github.com/risseraka/fm1-tracker-ketch | genkigenki/fm1-tracker-ketch `smk37` |
| Melodee | github.com/keremimo/melodee | genkigenki/melodee `smk37` (Melodee 1.0's flash map crossed protected ranges; redesigned) |
| FMEL-1 | github.com/AntonioAltea/fmel-1 | genkigenki/fmel-1 `smk37` |
| Frodhes | github.com/leonardoMirabal/frodhes | genkigenki/frodhes `smk37` |
| ZEN-1 | github.com/aceyprime/zen-1 | genkigenki/zen-1 `smk37` |
| OberVave | github.com/zvenson/obervave | author's own SMK support: github.com/zvenson/obervave/blob/main/SMK37.md |
| Felucca itself | github.com/hugelton/Felucca | genkigenki/Felucca `smk37` (PR hugelton/Felucca#237) — **the base layer for new Felucca-family firmware** |
| Clipper Pro | isod89 | SMK-37 build at isod89.github.io/clipper-pro/ |

## 4. FM-1 firmwares by the community (not yet on the SMK-37 unless noted)

All GPL-3.0 unless noted. Most are Felucca or SLOOP forks (check with `git merge-base`, see porting pointer in
SKILL.md). Websites usually include a browser emulator (`/emu/`) and an installer.

| Firmware | Author | Source |
|---|---|---|
| AMB-1 (MPL-2.0) | Charles Vestal | github.com/charlesvestal/fm1-amb |
| BEETLE (6-lane tracker) | Joppe Sikken | github.com/SikkenWorks/BEETLE |
| ChoralRoot | Quixotic7 | github.com/Quixotic7/ChoralRootFM1 |
| Clipper | isod89 | github.com/isod89/clipper-fm1 |
| CoralFlower | FicusFicusov | github.com/FicusFicusov/CoralFlower |
| CS-1 | twochannels | github.com/twochannels/CS-1 |
| CTL-1 (MPL-2.0) | Charles Vestal | github.com/charlesvestal/fm1-ctl |
| DUB-1 | sbegueria | github.com/sbegueria/fm1-dub |
| DUELL | balinthcom | github.com/oscillr/DUELL |
| ETCH | SikkenWorks | github.com/SikkenWorks/ETCH |
| Evander's Music Box | Mike Tsakiroglou | github.com/MikeTsak/Evanders-Music-Box--FM-1-LARP-firmware |
| Felucca (the origin) | Leo Kuroshita / Hügelton | github.com/hugelton/Felucca |
| Felucca 8 Patterns | echoe | github.com/echoe/Felucca_seq_per_track |
| Felucca [Salt] | ChanceTheMaker | github.com/ChanceTheMaker/Felucca |
| FiMba-1 | J. Adam Sowers | github.com/jadamsowers/fm1-fimba |
| FM-106 | PattF | github.com/patttf/fm-106 |
| FM1 Quest | hericdk | github.com/hericdk/fm1-quest |
| fm1-chord | math0ne | github.com/math0ne/fm1-chord |
| FMEL-1 | Antonio Altea | github.com/AntonioAltea/fmel-1 |
| FMini-1 | Guilherme Ruppert | github.com/ruppert/fmini-1 |
| FOMAJAM | konsumer | github.com/konsumer/fomajam |
| FoMni-1 | Charles Vestal | github.com/charlesvestal/fm1-fomni |
| Frodhes | Leonardo Mirabal | github.com/leonardoMirabal/frodhes |
| FuMi-1 | cartesive | github.com/cartesive/fumi-1 |
| GHOULBOX | Jason Persinger | github.com/jasonpersinger/ghoulbox-fm1-dungeon-synth |
| Golana | Gadlele | github.com/Gadlele/Golana |
| GR!MM | GRiMMBIENT | github.com/GRiMMBIENT/grimm |
| Hortator | DEADACTIVE | github.com/DeadActive/hortator |
| Jangada | zednaked | github.com/zednaked/jangada |
| JIANT FM | juanjiant-bit | github.com/juanjiant-bit/JIANT |
| Ketch | Adrien Risser-Zhuang | github.com/risseraka/fm1-tracker-ketch |
| LCD-4 | devrvega | github.com/devrvega/LCD-4 |
| MAKU | okumurari2 | github.com/okumurari2/maku |
| MC-1 | dspaudio | github.com/dspaudio/mc-1 |
| Melodee | keremimo | github.com/keremimo/melodee |
| MIN-1 | Reytian | github.com/Reytian/fm1-min1 |
| Niagara Drift | Evan Yerburgh | github.com/evanyerburgh/niagara-drift |
| NOIZ DEMONS | SPIKE the Percussionist | github.com/SPIKE-the-Percussionist/noiz_demons |
| OberVave | zvenson | github.com/zvenson/obervave |
| OPN-1 | putchdev | github.com/putchdev/opn-1 |
| ORBIT | dspaudio | github.com/dspaudio/orbit |
| Polly | Charles Vestal | github.com/charlesvestal/fm1-polly |
| PurpleMonkey | Quixotic7 | github.com/Quixotic7/PurpleMonkeyFM1 |
| Skiff | illuminus5 | github.com/illuminus5/skiff |
| SLOOP | isod89 | github.com/isod89/sloop-fm1 |
| SLOOP Floyd FM | René Bohne | github.com/renebohne/sloop-fm1 |
| sloopDX | zvenson | github.com/zvenson/dxsloop |
| Unholy Union | actuallysparky | github.com/actuallysparky/FM-1-Unholy-Union-generative-drone-firmware |
| winampFM | hericdk | github.com/hericdk/winampFM |
| X0X | Charles Vestal | github.com/charlesvestal/fm1-x0x |
| X0X-RMX | mr-roboto | mr-roboto.github.io/fm1-x0x-rmx |
| ZEN-1 | aceyprime | github.com/aceyprime/zen-1 |

FM-1 resource hub with more: github.com/aroum/fm1-custom-fw. FM-1 reverse engineering: github.com/AL-255/FM-1-RE.

## 5. Back to M-Vave's firmware (stock)

Our-style firmwares keep the keyboard's model name, so M-Vave's updater **M-UPGRADE** works directly. Official
packages (download from M-Vave yourself; never commit or redistribute them):

| Model | Product page | V016 package |
|---|---|---|
| SMK-37 Pro | m-vave.com/product?id=smk-37-pro | yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Pro/SMK-37%20Pro_016.fwsc |
| **SMK-37 Elite** | m-vave.com/product?id=smk-37-elite | yms-file-store.oss-cn-hongkong.aliyuncs.com/software/firmware/SMK-37Elite/SMK-37%20Elite_016.fwsc |
| others | m-vave.com/download | |

Known stock SHA-256 (from the SLOOP installer): SMK-37 Elite V016 `b2ee38ab…99cb6` (705,236 B, 20 blocks,
identity `SMK-37 Elite_016`), Elite V015 `6cb061bd…6253e`, Pro V016 `2d98ce72…bcfb0` (36 blocks), MKE-P37 V016
`4306ae5b…91429`. `fwsc_check.py` recognises all of them. The first custom install needs the keyboard on V016; on
V013/V015 update with M-UPGRADE first.

## 6. Hardware mods

- Knob caps (OpenSCAD, multi-colour 3MF, no supports; K1-K4 grey with symbols, K5-K8 track colours):
  makerworld.com/en/models/3425326-m-vave-smk37-colorful-knobs
- Loudspeaker mod: makerworld.com/en/models/3389238-m-vave-smk-37-loudspeaker-mod

## 7. Community and support

- Issues / help: github.com/genkigenki/fm1-to-smk37/issues · discussions per firmware repo
- Reddit: r/MVaveFirmware
- Hub credits: FM-1-RE (AL-255), kagaimiq's JieLi tools, Felucca (hugelton/kurogedelic), SLOOP (isod89).
  Unofficial; not affiliated with M-Vave.
