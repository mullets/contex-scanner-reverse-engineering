# Contex / HP wide-format scanners: reverse engineering and repair notes

> **Before swapping boards or firmware:** boot can automatically reset parameters after a PMB format mismatch or panel-ID change. Preserve calibration and retain the original panel; avoiding write commands alone is insufficient.

Open notes, measurements and tools from repairing and reverse engineering Contex-built wide-format scanners, starting with the **HP Designjet 815mfp scanner** (the Contex Cougar/Chameleon family, boards `SUCF00`/`SUCF01`; initial analysis of package `6G_1094`, Executable `1335` observed on 7 Dec).

Portuguese version (main): [README.md](README.md) · [Index of English notes](docs/en/README.md)

## The three scanners

| Scanner | Model index | State (24 Dec 2026) | Calibration |
|---|---|---|---|
| **HP Designjet 815mfp** (Contex GB67M) | [models/hp-designjet-815mfp](models/hp-designjet-815mfp/) | **Works.** Scans end to end with JETimage since 18 Dec: FireWire at S100 on XP (Code 10 solved), ATX supply. Open: stitch offset and brightness between cameras, camera A tilt, recalibration with the right sheet, final regulator board ([status](docs/en/hp815mfp-status-2026-12.md)) | [Kit M03 / R03 / R01 / R24](HP-815mfp/) — simulated tests; physical validation pending |
| **Contex Hawk-Eye G36** (HC68A, Vidar Nova 36e) | [models/hawkeye-g36](models/hawkeye-g36/README.md) (Portuguese) | Recognised over USB; camera errors 100-40076 / 100-40035 and hard start under diagnosis. On 23 Dec Scanner Maintenance recognised it (warning 55-105); photos show **one** camera (CBMB01). Root cause not confirmed | [R08 Test 9](models/hawkeye-g36/calibracao/R08/) and [Full Calibration R09–R12 LAB](models/hawkeye-g36/calibracao/Full-Calibration/R12/) — emulation only, nothing written to the scanner |
| **Contex HD Ultra i3650s** (RA67G, 5 cameras) | [models/hd-ultra-i3650s](models/hd-ultra-i3650s/) (Portuguese) | Work focused on rebuilding the calibration sheet (6779G014 / 6798G016); no electrical repair recorded | [Full Calibration R08](models/hd-ultra-i3650s/R08/) — digital tests; print and machine validation pending |

Boards, supplies, firmware and sheets are **not interchangeable** between these models without evidence. The Hawk's supply is not the 815's PPQ-1003D, and its 42″ sheet (6799D171) fails on the 815.

## HD Ultra i3650s · Full Calibration R08

[**Print R08 with center arrow**](models/hd-ultra-i3650s/R08/CAMP_HD_Ultra_Full_Calibration_R08.pdf?raw=true) · [R08 checks](models/hd-ultra-i3650s/R08/) · [Print specifications (PT)](models/hd-ultra-i3650s/R07/IMPRESSAO.md) · [Tests and revision history](models/hd-ultra-i3650s/)

Print one 1,105 × 593 mm sheet at 100%. The center arrow points toward the leading edge. R08 keeps the R07 targets. Physical validation is pending.

## HP 815mfp · Print sheets and technical manual

[Open the complete kit](HP-815mfp/) · [English](HP-815mfp/en/) · [Português](HP-815mfp/pt-BR/)

| Português / PDF | English / PDF | Print size |
|---|---|---|
| [**M03 · Manual técnico**](HP-815mfp/pt-BR/815-M03_Manual_A4.pdf?raw=true) | [**M03 · Technical manual**](HP-815mfp/en/815-M03_Manual_A4_EN.pdf?raw=true) | A4 · 9 pages |
| [01 · R03 · Ajuste óptico](HP-815mfp/pt-BR/815-01-R03.pdf?raw=true) | [01 · R03 · Optical adjustment](HP-815mfp/en/815-01-R03_EN.pdf?raw=true) | 1100 × 120 mm |
| [02 · R01 · Foco fino](HP-815mfp/pt-BR/815-02-R01.pdf?raw=true) | [02 · R01 · Fine focus](HP-815mfp/en/815-02-R01_EN.pdf?raw=true) | 1066.8 × 240 mm |
| [03 · R24 · Alinhamento e cor](HP-815mfp/pt-BR/815-03-R24.pdf?raw=true) | [03 · R24 · Alignment and color](HP-815mfp/en/815-03-R24_EN.pdf?raw=true) | 1066.8 × 600 mm · 42″ |

**Print the three targets at 100%.** R24 is the selected 42-inch proof. R25 is a comparison only. Mount R03 on its holder. Never feed it loose. Results are simulated and the printed colors are unmeasured.

## Why this exists

These scanners are 20 years old, the manufacturer has no practical support path for them, and the people who own them (here: a heritage-archive nonprofit digitizing architectural drawings in São Paulo, Brazil) cannot buy a replacement board or a service manual with schematics. When one fails, the only options are scrap, or learn how it works. This repository is the "learn how it works" option, written down so the next owner does not start from zero.

Support status, model family and manufacturing years are collected in [docs/en/models-and-support.md](docs/en/models-and-support.md). Short version: some of it is documented by the vendor, some is reported by the owner and not independently verified, and each statement is labelled.

## How to read the notes

Every claim carries one of these labels, because a repair guide that mixes measurements with guesses is worse than none:

| Label | Meaning |
|---|---|
| **FACT** | Read in a photo, in the manual, or in the firmware code, with the source or address given |
| **MEASURED** | A multimeter or oscilloscope reading on the real unit, with date |
| **REPORTED** | Said by the owner or a third party; not checked |
| **DEDUCTION** | An inference. Marked so nobody builds on it by accident |
| **UNVERIFIED** | A thing we looked for and did not confirm |

## Contents

| Path | What is in it |
|---|---|
| [docs/en/README.md](docs/en/README.md) | **Index of all English notes** — every Portuguese note in `docs/pt-BR/` now has an English translation |
| [docs/en/hp815mfp-power-and-firewire-2026-12-07.md](docs/en/hp815mfp-power-and-firewire-2026-12-07.md) | TI source review and power/reset/FireWire bench plan of 7 Dec (historical) |
| [docs/en/models-and-support.md](docs/en/models-and-support.md) | Model family, similar models, years, support situation |
| [docs/en/hp815mfp-status-2026-12.md](docs/en/hp815mfp-status-2026-12.md) | **Start here (Dec 2026): what fixed what — FireWire S100, power, JETimage** |
| [docs/en/hp815mfp-findings.md](docs/en/hp815mfp-findings.md) | What we know about the 815mfp: hardware, power, panel LEDs, FireWire, serial console, firmware |
| [docs/en/hp815mfp-test-log.md](docs/en/hp815mfp-test-log.md) | Everything tested, 4–18 Dec, with results (full translation) |
| [docs/en/hp815mfp-bench-checklist.md](docs/en/hp815mfp-bench-checklist.md) | Step-by-step bench plan (oscilloscope, FireWire on macOS and Linux) |
| [docs/en/hp815mfp-updates-2026-12-05.md](docs/en/hp815mfp-updates-2026-12-05.md) | 5 Dec update: nameplate, panel LED names, DIP switch, firmware-to-component links |
| [docs/en/cheap-psu-solution.md](docs/en/cheap-psu-solution.md) | Unvalidated proposal; protection under review (~R$ 120 before revision): ATX for 12 V only + adjustable buck modules for 5.3 V and 3.3 V, with fuse and TVS |
| [docs/en/equivalents-and-errors.md](docs/en/equivalents-and-errors.md) | Scanner relatives (Tx family with FireWire; the Cougar 36 is not equivalent) and everything known about both faults: PSU and FireWire Code 10 |
| [research/equivalentes-erros/](research/equivalentes-erros/README.md) | Ten-language search on both faults: synthesis and bench plan |
| [research/j12-console/](research/j12-console/README.md) | Serial console on J12: wiring, adapter, safe commands and logging tool |
| [research/projetos-abertos/hackaday.md](research/projetos-abertos/hackaday.md) | Similar projects on hackaday.io: FireWire on Raspberry Pi, Mean Well carrier boards |
| [research/projetos-abertos/catalogo.md](research/projetos-abertos/catalogo.md) | Catalogue of 43 tools, connectors (Flux MCP, KiCad, SPICE) and reference designs (Portuguese) |
| [research/foruns](research/foruns/README.md) | Forum research (Copytechnet, Elforum, Elektroda): similar cases, refurbished LPS PSU, Hawk = HC68A (Portuguese) |
| [docs/en/open-questions.md](docs/en/open-questions.md) | What is still unknown |
| [design/psu-v2/](design/psu-v2/) | Design study for a replacement supply (24 V certified unit + custom board), paused behind cheap experiments |
| [research/psu/](research/psu/) | Web research on the PPQ-1003D power supply: datasheets, repair reports, test plan, Brazilian sources |
| [models/](models/) | One folder per scanner model we own; the 815mfp is first |
| [hardware/maps/](hardware/maps/) | Annotated board photos: test points, connectors, CPU pins |
| [tools/](tools/) | Firmware analysis scripts, FPGA image parser, an ESP32 power-rail monitor, map generator |
| [analysis/pt-BR-raw/](analysis/pt-BR-raw/) | Detailed firmware notes (error table, console commands, I/O map, modules, component list). **Portuguese only for now** |
| [checksums/](checksums/) | SHA-256 of reference files used in the tests |
| [backups/](backups/) | Parameter backup history and references |

## Safety

The scanner's power supply has a ~400 V primary side. Measure only the secondary side, and only with an isolation transformer if you ever have to probe the primary. Do not run write, erase or calibration commands on the scanner while the cause of the fault is unknown: some of them erase factory data that cannot be recreated.

## Status

**Update, 24 Dec 2026.**

- **HP 815mfp: works.** It starts on an ATX supply, talks to Windows XP over FireWire at S100 (Code 10 solved) and scans end to end with JETimage (first full scan on 18 Dec). Still open: stitch offset and brightness between the two cameras, recalibration after "Erase Parameter Blocks", and the final power-supply board. Summary: [docs/en/hp815mfp-status-2026-12.md](docs/en/hp815mfp-status-2026-12.md). The older notes describe the fault-finding stage.
- **Hawk-Eye G36: under diagnosis.** USB works; camera/FPGA errors and a hard start that looks like the 815's. Calibration sheet rebuilt up to R12 LAB, tested only in emulation.
- **HD Ultra i3650s: calibration sheet R08 ready to print**; physical validation on the machine pending.

## Contributing

If you own a Cougar, Chameleon, Hawk-Eye or HD Ultra scanner, photos of your boards, firmware version strings (`hello`, `show status` on the serial console) and measurements are the most useful contribution. Open an issue and label what you measured and what you guessed.

## License

Code: MIT ([LICENSE-CODE](LICENSE-CODE)). Text, tables and annotated images: CC BY 4.0 ([LICENSE-DOCS](LICENSE-DOCS)). The owner can change this before publishing.

HP, Designjet, Contex and other names are trademarks of their owners. This project is not affiliated with or endorsed by them.
