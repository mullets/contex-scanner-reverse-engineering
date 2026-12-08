# Página do projeto no hackaday.io — rascunho

## Name
Reviving the Contex / HP Designjet 815mfp scanner

## Summary (curto, ~140 caracteres)
Repairing and reverse engineering an unsupported Contex wide-format scanner (HP 815mfp): PSU, FireWire, firmware console.

## Description
The HP Designjet 815mfp pairs a printer with a 42" Contex scanner (nameplate GB67M, made in Denmark). We use it at CAMP in São Paulo, Brazil, to digitize an archive of modern architecture drawings. HP and Contex no longer support it, so we are documenting the repair in the open.

**The three faults**
1. **FireWire:** Windows sees the scanner by name but shows "Code 10" (sbp2port, STATUS_IO_DEVICE_ERROR). Same result on three PCs (original Win2000 panel PC, an iMac with XP SP3 and WIDEsystem 5.0.1), two FireWire interface boards, several cables and cards.
2. **Power-up:** with the original Mean Well PPQ-1003D (already recapped) the scanner often does not start; unplugging and replugging the main-board power connector (J18) gets it going. A PC ATX supply starts it first time. DC levels are within the manual limits on a good start; ripple and start-up are still to be scoped.
3. **Camera stitching:** ERROR 32-144, camera A (the one with the vertical alignment motor) finds no stitching wire, camera B finds it.

**What works now (7 Dec 2026)**
- **Service console on J12:** real RS-232 levels, 111607 baud 8N1, read with an FTDI USB-RS232 adapter and picocom. It prints the whole boot (versions, board IDs, self-tests, camera loading, FireWire chip) and accepts text commands such as `show status`, `show pmb`, `show scsi status`, `show trace` and `inw reg` (read a hardware port). Warning: a line starting with a digit opens a hidden test menu; one test writes the EEPROM.
- **FireWire board alive:** the TI TSB43AA82 is detected, bus resets reach the CPU, self-ID reports two nodes, the PC reads the Config ROM (SBP-2, LUN type 06). But no SBP-2 login ever succeeds.
- **Config ROM:** root, unit and text leaves have correct CRCs; the bus-info block CRC looks wrong (stored EBE1 vs computed 848B). Whether hosts reject the device because of it is **not proven**.
- **Grounding:** the FireWire board was mounted without its screws; bonding it to the chassis stabilized its rails but did not fix the login.

**Next**
- Scope ripple on the FireWire board rails with the original PSU.
- Clean and inspect the J21 connector between the main board and the FireWire board.
- Boot Linux (firewire-sbp2) on the iMac with the console logging, to see exactly where the login fails.
- Mechanical check of camera A (alignment belt, stitching wire) before any adjustment.

Everything (logs, measurements, maps, firmware notes, failed ideas) is on GitHub, Portuguese first with English versions. No vendor firmware or service manuals are published.

**Help wanted:** if you own an HP 4200, cc800ps, 815mfp or a Contex Cougar/Chameleon/Crystal Tx scanner that still talks over FireWire, we would love to know its firmware (Executable/build in the boot banner) and PC software versions.

## Details
**Hardware**
- Main board SUC: Intel 386EX, Altera APEX and FLEX FPGAs, AMD flash, parameter block (PMB) in flash.
- FireWire interface board IMDB (TI TSB43AA82, SBP-2), plugged into J21.
- Two CBIA06(L) camera boards with CCDs; both carry the same factory-looking resistor-and-wire modification.
- Power supply: Mean Well PPQ-1003D (3.3 / 5.3 / 12 / 24 V).

## Links
- GitHub: https://github.com/mullets/contex-scanner-reverse-engineering
- CAMP — Casa da Arquitetura Moderna Paulista: https://camp.arq.br

## Tags
contex, hp-designjet, wide-format-scanner, reverse-engineering, firewire, ieee1394, sbp2, 386ex, mean-well, power-supply-repair, firmware, serial-console

## Components
- 1 × Contex GB67M scanner (HP Designjet 815mfp)
- 1 × Mean Well PPQ-1003D power supply
- 1 × Main board SUC (Intel 386EX)
- 1 × FireWire board IMDB (TI TSB43AA82)
- 1 × USB-RS232 cable, FTDI (for the J12 console)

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
Title: 7 Dec 2026: console working, FireWire alive but no SBP-2 login
Body: J12 console wiring and commands, FireWire register reads, Config ROM decode and bus-info CRC, grounding test, camera map, next steps. Link to docs/pt-BR/hp815mfp-resumo-2026-12-07.md and hardware/maps/.
