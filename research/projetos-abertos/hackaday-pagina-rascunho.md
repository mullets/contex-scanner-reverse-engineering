# Página do projeto no hackaday.io — rascunho

## Name
Reviving the Contex / HP Designjet 815mfp scanner

## Summary (curto, ~140 caracteres)
Repairing and reverse engineering an unsupported Contex wide-format scanner (HP 815mfp): PSU, FireWire, firmware console.

## Description
The HP Designjet 815mfp pairs a printer with a 42" Contex scanner (nameplate GB67M, Cougar/Chameleon family, made in Denmark). We use it at CAMP in São Paulo, Brazil, to digitize an archive of modern architecture drawings.

**History of the faults.** FireWire was always the problem: from day one Windows recognized the scanner by name but showed "Code 10", on three PCs, two interface boards, two ports and two cables. Then, suddenly, the scanner stopped powering on. It only started again after unplugging and re-plugging the power connector on the main board (J18), sometimes several times. A PC ATX supply starts it first time. The original PSU already went to a repair technician, with no change, and two main boards were tried. The panel also shows a camera error.

**Two sister scanners.** We also own a Contex Hawk-Eye G36 with a very similar power fault (the power connector must be re-plugged to start it) and the same camera error, and a Contex HD Ultra whose calibration sheet is missing. Contex declined to help and suggested buying a new scanner, about US$ 50,000. So we are documenting everything in the open.

So far: static analysis of the 6G_1094 firmware (Intel 386EX, Altera FPGAs, TI TSB43AA82A FireWire link), a map of the main board (SUCF01), deep research on the Mean Well PPQ-1003D supply (discontinued in 2017), a 10-language search for similar failures, and a plan to read the firmware's serial console on connector J12.

All documentation is on GitHub in **both English and Portuguese** (Portuguese is the main language; every report has an English version).

## Details
**Hardware**
- Main board SUCF01: Intel 386EX, Altera FPGAs, flash with parameter blocks, SafeRam in an I2C 24C16 EEPROM.
- FireWire interface board IMDB01 (TI TSB43AA82A, SBP-2). Camera boards CBE/CBF, two CCD cameras.
- Power supply: Mean Well PPQ-1003D (3.3 V / 5.3 V / 12 V / 24 V), FAN4803 PFC/PWM controller, mag-amp post-regulator on 3.3 V, latching OVP (BT169D).

**What we found**
- The PPQ-1003D latches its over-voltage protection until AC is removed, needs a minimum load on 5 V and 12 V, and the 3.3 V trimmer only covers 3.14–3.63 V.
- In the firmware, boot always reaches FireWire init and loads the Config ROM (that is why Windows sees the name), but if any error is active the init task enters an endless loop and never finishes. That can explain Code 10 without any FireWire hardware fault. Still to be proven on the bench.
- The firmware console is SIO1 at ~111,607 baud (divisor 7 on a 12.5 MHz clock), CR line ending, no password. Lines starting with a digit run hidden hardware tests immediately; one of them writes the EEPROM. We wrote a logger that only sends read-only commands.
- Low-cost power fix under test: a PC ATX supply for 12 V only, plus two adjustable buck modules for 5.3 V and 3.3 V, each with an input fuse and an output TVS (about US$ 25).

**Next** (a basic Chinese oscilloscope arrives next week)
- Identify J12 pins safely, capture the boot log, run `show scsi status` with and without the FireWire cable.
- Linux `firewire-sbp2` test to separate Windows driver issues from scanner issues.
- Scope the PSU start-up and test the minimum-load theory.

Everything (findings, tests, scripts, failed ideas) is on GitHub in English and Portuguese. No vendor firmware or service manuals are published.

Help wanted: if you own a Contex Cougar/Chameleon Tx, a Vidar Atlas/Select P36, an HP 4200 or cc800ps, or know the J12 console, please comment.

## Links
- GitHub: https://github.com/mullets/contex-scanner-reverse-engineering
- CAMP — Casa da Arquitetura Moderna Paulista: https://camp.arq.br

## Tags
contex, hp-designjet, wide-format-scanner, reverse-engineering, firewire, ieee1394, sbp2, 386ex, mean-well, power-supply-repair, firmware, serial-console

## Components
- 1 × Contex GB67M scanner (HP Designjet 815mfp)
- 1 × Mean Well PPQ-1003D power supply
- 1 × Main board SUCF01 (Intel 386EX)
- 1 × FireWire board IMDB01 (TI TSB43AA82A)
- 1 × USB-RS232 cable, FTDI (for the J12 console)
- 2 × Adjustable DC-DC buck modules, 20 A (5.3 V and 3.3 V)

## Imagens (ordem)
1. capa.jpg — capa do projeto
1b. project-board-en.jpg — quadro do projeto em inglês (versão do whiteboard)
2. placa-principal-SUCF01.jpg — mapa anotado da placa principal
3. cpu-386ex-pinos.jpg — mapa dos pinos da CPU
4. fonte-PPQ-1003D-primario.jpg — área do controlador da fonte
5. conector-J12-console.jpg — J12, J5, SW1
6. painel-L1-L4.jpg — painel de LEDs
7. placa-camera-CBE.jpg — placa de câmera

## Primeiro log (Project log 1)
Title: Where we are: power, FireWire Code 10 and a hidden init loop
Body: Summary of the three faults, what the firmware shows about the init failure loop, the J12 console plan, and the low-cost power fix. Link to the repository synthesis pages.
