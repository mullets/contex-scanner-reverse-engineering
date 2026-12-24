# Bench plan — Tuesday 8 Dec 2026

*Translated from [docs/pt-BR/roteiro-bancada-2026-12-08.md](../pt-BR/roteiro-bancada-2026-12-08.md). Historical plan; the scanner works since 18 Dec — see [status](hp815mfp-status-2026-12.md).*

Version 1 (night of 7 Dec). Brings together the 10 FireWire studies (research/firewire-2026-12-08/) and the start of the power-supply investigation (research/fonte-2026-12-08/, 15 studies running; this plan was to be updated with them).
Order: from cheapest and risk-free to most laborious. Mark each step as done and paste the console output from picocom.

## Rules for the whole day
- Console: never start a line with a digit, +, /, * or -; never press Enter on an empty line; never `tr` with a number or with 3+ words.
- Double backup before any write (PMB, saferam). Today **nothing needs to be written**: sci=3 is already on and is the most useful level.
- Supply: mains and the bulk capacitor can kill. Open the supply only unplugged and with the bulk discharged and measured.
- Do not publish the GUID (EUI-64). It shows up in `ioreg`, `dmesg` and the console.
- SKD panel always connected at start-up; do not touch the ID switch.

## Block 0 — Preparation (15 min)
1. Laptop with picocom logging: `sudo picocom -b 111607 -g console-2026-12-08.txt /dev/ttyUSB0`.
2. Backup to file, typing on the console: `show trace levels`, `show pmb`, `show pmb 0`, `show pmb 1`, `show saferam`, `show status`, `show errors`, `show scsi status`.
3. Note the boot line "WRITE CONFIG ROM 00" (does the bus-info CRC change at every boot? hypothesis H5b).

## Block 1 — FireWire without Windows: macOS + ioreg (zero cost, 20 min)
[fact, study 09] macOS attempts the SBP-2 login on its own with this scanner.
1. Scanner FireWire cable to the 2011 MacBook (or the iMac in macOS). Scanner on, console logging.
2. Wait 2 min. In Terminal: `ioreg -p IOService -w0 -l -r -c IOSCSIPeripheralDeviceNub > ~/ioreg-scsi.txt` and `ioreg -p IOService -w0 -l -r -c IOFireWireSBP2LUN > ~/ioreg-lun.txt`.
3. On the scanner console, without touching the cable: `inw reg 0x1018`, `inw reg 0x101c`, `inw reg 0x108c`, `inw reg 0x1088`, `inw reg 0x1074`, `inw reg 0x1064`, `inw reg 0x10c4`, `inw reg 0x10c0`, then `show trace` and `show scsi status`.
4. Reading:
   - A type-6 SCSI node with the scanner's vendor/product appears → login and INQUIRY work over FireWire → Code 10 is Windows'.
   - The LUN exists but not the SCSI node → login also failed on the Mac → problem in the scanner.
   - Console shows "SBP LOGIN" → the request arrived; nothing and registers at default (9008h, 0F00h) → the request did not reach the chip.

## Block 2 — The IMDB's other FireWire port (10 min)
[report, Chameleon Tx 36] a dead port gave the same Code 10.
1. Move the cable to the IMDB's other port (hot-swapping the cable is allowed).
2. Repeat Block 1 (or "Enable" on XP) and the same readings.

## Block 3 — On XP, cheap data collection (20 min)
1. Time from "Enable" until Code 10 (immediate = error returned; ~5 s = timeout).
2. Copy the full sbp2port event (Data tab, in bytes).
3. Right after, the same `inw reg` readings as Block 1.
4. Device Manager: hardware and compatible IDs; driver file versions.

## Block 4 — Supply: measurements without opening (45 min)
1. Starts: 10 starts in a row with the PPQ, noting which start without replugging J18 (spreadsheet).
2. DC voltages on a good start at the main board's test points and on the IMDB (+3.3V_A1, +5.0V_D1, R34, reference GND_T1).
3. Ripple with the DSO152 (1x probe, ground spring on the point's capacitor, AC coupling): IMDB 3.3 V and 5 V, 12V_CAM, 5V_CAM, +5, +3. Photo of each screen. Repeat with the ATX (A–B–A).
4. Before connecting the FireWire cable: AC voltage between the scanner chassis and the PC chassis.
   (Studies 09, 10 and 14 in research/fonte-2026-12-08/ were to detail dummy load, ripple and start-up capture with the ESP32.)

## Block 5 — J21 and IMDB (30 min, everything off)
1. Close-up photos: J21 from the front with a ruler, the IMDB connector, the back of the J21 area.
2. Clean with 99% isopropyl on both sides; plug and unplug 3–5 times; screw the IMDB at the 3 points.
3. Repeat Block 1.
4. Optional: diode mode, red probe on GND, black on each J21 solder joint; compare with another main board (a pin reading "OL" on one and ~0.5 V on the other = open line).

## Block 6 — Linux on the iMac (1 h, if Blocks 1–3 do not settle it)
Full plan: research/firewire-2026-12-08/04-linux-imac-roteiro.md (Debian 13.8 live DVD, boot with Option, `modprobe.blacklist=firewire_sbp2 firewire_ohci.debug=3`, then `modprobe firewire_sbp2`).
Read: the speed in "created device fwN … S400/S200/S100" and the answer to the write at `fffff0010000`. *(This is the block that eventually found the cause, on 15 Dec.)*

## Block 7 — Camera A (30 min, without loosening adjustment screws)
1. Check the O-ring (belt) of camera A's vertical adjustment motor, intact and in place.
2. Check the stitch wire above the central lamp.
3. Photo of the J13–J16 silkscreen next to the 1st connector.
4. Mechanical plan: research/noite-2026-12-07/04-cameras-alinhamento.md, section 3.

## At the end of the day
- `set trace level sci 0` only after the FireWire tests (1 write); `halt adjust off` only when the stitching is solved.
- Upload the picocom files, photos and spreadsheets to Git (GUID removed).
