Draft reply for the Copytechnet thread "HP 815mfp scanner problem"
(https://www.copytechnet.com/forum/tech-support/hp/1648425-hp-815mfp-scanner-problem).
Status: waiting for Rafael's approval of the text. Not posted.

---

**Update after a long bench session: where we are with the 815mfp (Contex GB67M) Code 10**

Hi all, a long update, in case it helps someone else with this scanner. Everything is documented, with logs, in an open repository: https://github.com/mullets/contex-scanner-reverse-engineering

**Short history**
- Since 2024: the scanner (HP Designjet 815mfp / Scanner 4200, Contex GB67M, FireWire IMDB interface) showed Code 10 in Windows on every PC we tried, plus a hard power-on (sometimes it only started after reconnecting the main-board power).
- Already done: PSU (Mean Well PPQ-1003D) recapped, a second main board (SUCF01) and a second FireWire board borrowed from a colleague, several cables and FireWire cards, three PCs (original Advantech PPC-153T panel with Win2000 SP4 and a VIA VT6306 card; an iMac with Agere FireWire running XP SP3 with WIDEsystem 5.0.1 build 61487, the last XP release).

**Observations and interpretations (distinguished below)**
1. **We can read the service console, and it is the best diagnostic tool on this scanner.** It is the 3-pin header J12 on the main board, and it uses RS-232 levels: never connect a TTL/3.3 V adapter directly.
   - Wiring, with a USB-RS232 (FTDI) adapter to a DB9: J12 pin 3 (scanner TX) → DB9 pin 2; J12 pin 1 (GND) → DB9 pin 5; J12 pin 2 (scanner RX) → DB9 pin 3. Only that last wire is needed for sending commands; read-only works without it.
   - Settings: **111607 baud**, 8N1, no flow control (a non-standard rate; the FTDI handles it). On Linux: `sudo picocom -b 111607 -g log.txt /dev/ttyUSB0` (exit with Ctrl+A, Ctrl+X). We ran it on a Linux laptop next to the scanner and reached it over SSH.
   - It prints the whole boot: firmware/boot/FPGA versions, board IDs, DIP switches, the parameter block, the self-tests, camera loading, the FireWire chip, and every error with its code.
   - It accepts text commands: `show status`, `show pmb`, `show saferam`, `show errors`, `show scsi status`, `show trace` (prints the boot log kept in RAM without rebooting), `inw reg 0x…` (reads a hardware port). An unknown command answers "Ha!".
   - Careful: a line starting with a digit (or + / * -) opens a hidden test menu, and one of its tests writes the EEPROM. An empty Enter repeats the last test. Some commands (`halt adjust`, `set trace level`, `set sn`, the erase commands) write the flash.
2. **The borrowed main board** (FPGA package 0026) failed with ERROR 40-76 "FPGA CB done error" with our CBIA06L camera boards. **Our board** (SUCF00, FPGA code 0021, Executable 1335 of Nov 2007) loads both cameras ("CBs found: AB OK"). Note: CBIA cameras need firmware ≥ R61 B1172 and SCSI DIP switch 6 ON.
3. **Extended Thickness** (both media-thickness sliders out) blocks the power-on light correction. The white background plate (6729D803R01 for 36") had been moved to another scanner.
4. **The adjust loop.** The firmware retries a failed adjustment forever. `halt adjust on` (writes one PMB field) makes it stop at NOT_READY instead; undo with `halt adjust off`. Our remaining image error is ERROR 32-144 stitching: camera A finds 0 wires, camera B finds the wire near pixel 1088. We suspect camera A is out of position (it was removed once).
5. **FireWire, the main point.** With `set trace level sci 3` (writes the PMB; undo with 0), the console prints the IEEE 1212 Config ROM that the firmware writes into the TI TSB43AA82: vendor 0x0008C3, Unit_Spec 0x00609E / version 0x010483 (SBP-2), command set 0x0104D8, LUN type 06 (scanner), model 0x25, text "hp 815mfp". Windows reads it, and the device appears with its name.
   - Reading the chip registers from the console (`inw reg 0x1014`, `0x108c`, `0x101c`, `0x1018`): the chip is **not** in busy mode (Bsy0 = 0), and the management agent is enabled and idle (MAgtVld = 1, MAgtBsy = 0). No agent-write interrupt is pending.
   - `show scsi status`: "Login node ID: 3Fh, EUI64: FFFF…", so no active login is recorded in that snapshot; all displayed transaction error counters are 0.
   - The XP event log shows sbp2port with 0xC0000185 (STATUS_IO_DEVICE_ERROR). When we disable/enable the device in Windows, **no login was observed or accepted on the scanner** in that test. Host-side capture is still needed to establish whether a login write was transmitted and what response it received.
   - **Reported Config ROM bus-info CRC mismatch (not independently reproduced in this review).** Recomputing the IEEE 1212 CRC-16 over the live ROM: root directory, unit directory and both text leaves are correct, but the project calculated EBE1 versus an expected 848B for the bus-info header. Reproduction requires the complete ROM: public logs omit the GUID quadlets. The earlier static analysis of package 6G_1094 found a calculation over 0x420 rather than 0x20 quadlets; the relation of that binary to the installed Executable 1335 must still be demonstrated.
6. **Grounding.** Our FireWire board had no mounting screws. Its 3.3 V swung from 3.17 to 3.30 V, and its ground sat 20–70 mV off the chassis. After chassis bonding, readings were reported as 3.20–3.35 V, but these meter ranges do not establish fast-noise performance or a measured improvement in stability. The login is still missing. The borrowed FireWire board had corrosion on its connector and stopped being detected ("IM board NOT present").

7. **Camera boards.** Both camera boards (CBIA06(L), 6733E-05) carry the same red resistor and wire soldered across pads next to the flat-cable connector, in the same place on each. Because both have it, it looks like a standard modification rather than a one-off repair, but we have not confirmed what it does. Does anyone know this mod?

**Where we are today**
- **We still cannot connect over FireWire.** Code 10 on Win2000 (with the borrowed FireWire board) and on XP (with both boards, before and after grounding).
- The board is detected, self-ID reports two nodes without an error, and the ROM is readable. These show partial operation, not a complete hardware or supply health check.
- One hypothesis is host rejection of the claimed bus-info CRC mismatch. A parallel priority is a controlled PSU/reset test; earlier ATX tests were outside the scanner rail limits. This is **not proven**. Against it: we do not know whether this same firmware (Executable 1335) ever worked with the original panel PC. In favour of a firmware change at some point: the stored parameter block was written by a newer format (3) than the current firmware uses (2).
- Still open: PSU start-up and ripple (to be measured with a scope), the camera A stitching, and a test with the original Win2000 panel PC using our grounded FireWire board.

**Questions for anyone who still has one of these working**
- Which scanner firmware (Executable/build number in the boot banner) runs on a working 815mfp/4200 with the HP panel PC?
- Has anyone seen a working one log in under Linux (firewire-sbp2), or with a bus-info CRC like this?
- Any experience with Windows rejecting an SBP-2 device because of the bus-info CRC?

Attached: the bench, the J12 → DB9 wiring diagram, and the resistor mod on both camera boards. Board photos (ours and the borrowed SUCF01) are in the repo under hardware/photos/.

Thanks to everyone who answered before, especially Kiran. Logs, firmware notes and the test log are in the repo above (Portuguese first, some English).
