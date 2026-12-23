# Contex / HP wide-format scanners: reverse engineering and repair notes

> **Before swapping boards or firmware:** boot can automatically reset parameters after a PMB format mismatch or panel-ID change. Preserve calibration and retain the original panel; avoiding write commands alone is insufficient.

Open notes, measurements and tools from repairing and reverse engineering Contex-built wide-format scanners, starting with the **HP Designjet 815mfp scanner** (the Contex Cougar/Chameleon family, boards `SUCF00`/`SUCF01`; initial analysis of package `6G_1094`, Executable `1335` observed on 7 Dec).

Portuguese version (main): [README.md](README.md)

## HD Ultra i3650s · Full Calibration R07

[A4 proof](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf?raw=true) · [Full sheet](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf?raw=true) · [24-inch roll](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf?raw=true) · [Print specifications (PT)](models/hd-ultra-i3650s/R07/IMPRESSAO.md)

R07 widens the IT8 frame to 0.75 mm and keeps the 1,105 × 593 mm sheet size. Emulated WIDEsystem routines completed color adjustment and verification in 40 of 45 scenarios. Physical tests remain pending. Start with the A4 print proof at 100% scale.

[Report (PT)](models/hd-ultra-i3650s/R07/CAMP_HD_Ultra_Validacao_R07.pdf?raw=true) · [Code and tests](models/hd-ultra-i3650s/R07/) · [R07 package](models/hd-ultra-i3650s/pacotes/CAMP_HD_Ultra_Validacao_R07.zip?raw=true) · [Revision history](models/hd-ultra-i3650s/) · [R04B tests](models/hd-ultra-i3650s/R04/estresse/)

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
| [docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md](docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) | Current TI source review and unexecuted power/reset/FireWire bench plan (Portuguese, English summary) |
| [docs/en/models-and-support.md](docs/en/models-and-support.md) | Model family, similar models, years, support situation |
| [docs/en/hp815mfp-findings.md](docs/en/hp815mfp-findings.md) | What we know about the 815mfp: hardware, power, panel LEDs, FireWire, serial console, firmware |
| [docs/en/hp815mfp-test-log.md](docs/en/hp815mfp-test-log.md) | Everything tested so far, with results |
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
| [checksums/](checksums/) | SHA-256 of the proprietary files we worked from, so results are reproducible without redistributing them |
| [backups/](backups/) | Where scanner parameter backups go (kept private, see below) |

## What is deliberately not in this repository

Firmware images, the vendor installers, the FPGA configuration files, the service manual PDFs and anything extracted from them are **copyrighted by their owners** and are not redistributed here. `checksums/SHA256SUMS-proprietary.txt` lists exactly which files we used. Scanner parameter backups (`backup.pmb` and similar) contain the serial number and the factory calibration of one specific machine, so they are git-ignored by default. See [NOTICE.md](NOTICE.md).

## Safety

The scanner's power supply has a ~400 V primary side. Measure only the secondary side, and only with an isolation transformer if you ever have to probe the primary. Do not run write, erase or calibration commands on the scanner while the cause of the fault is unknown: some of them erase factory data that cannot be recreated.

## Status

Work in progress. The 815mfp does not start reliably and its FireWire link fails with Windows Code 10; the cause is not yet isolated. J12 works (RS-232, 111607 baud); the original main board loads the cameras but stitching still fails. Boot rewrote the PMB after a format mismatch. Prioritize the [controlled power/reset/FireWire plan](docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md); the cause of Code 10 and possible permanent damage remain open.

## Contributing

If you own a Cougar, Chameleon, Hawk-Eye or HD Ultra scanner, photos of your boards, firmware version strings (`hello`, `show status` on the serial console) and measurements are the most useful contribution. Open an issue and label what you measured and what you guessed.

## License

Code: MIT ([LICENSE-CODE](LICENSE-CODE)). Text, tables and annotated images: CC BY 4.0 ([LICENSE-DOCS](LICENSE-DOCS)). The owner can change this before publishing.

HP, Designjet, Contex and other names are trademarks of their owners. This project is not affiliated with or endorsed by them.
