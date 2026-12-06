# HP Designjet 815mfp: bench plan

**Rule:** observe and measure only. Do not write, erase or calibrate anything. Photograph before touching.

Three questions this session must answer:
1. Is the hard start caused by the PSU, the J18 connector or the rail ramp?
2. Is the camera fault Ready 2x (camera board, 40-xx) or Wait 2x (30-141 light profile)?
3. Does the scanner speak FireWire correctly (Windows problem) or not (scanner problem)?

## 0. Materials and safety

Bring: oscilloscope with 10x probes and a short ground spring, multimeter, a Mac with native FireWire, a short FireWire 6-6 cable, phone on a tripod, isopropyl alcohol, lint-free cloth.

- Measure the PSU **secondary** only, ground clip on a GND pad confirmed by continuity. Never probe the primary (about 400 V).
- Opened PSU: unplug, wait 5 min, discharge the primary capacitor with a 10 kΩ 5 W resistor, confirm 0 V.
- One instrument at a time: oscilloscope tests with the Mac disconnected, Mac tests with the scope disconnected. Connect FireWire with everything off.
- An autotransformer does not isolate. Use an isolation transformer if the primary must be probed.
- **Never power the main board without the original SKD panel connected** (night report 69, 6 Dec). The firmware compares the ID switch read from the panel with the stored one and, if they differ, writes default values, which erases stitching and calibration. Do not use another scanner's panel either. **Confirmed in the firmware (report 79):** error 147 does not prevent the write. A panel with a bad contact has the same effect, including when J18 is re-seated. At every start-up, check the console line "Switches: KBD: 1Bh". If another value, error 147 or "Using stored KBD switch setting" appears, power off and check the panel cable. Silent console = nothing written; once "keyboard switch has changed" appears, it is too late. In the emulator (report 81), key 1Ah erased the PMB and calibration; key 00h gave error 147 and kept the calibration but rewrote a PMB copy in flash. Neither case is safe.
- Before each session, save the output of `show pmb` and `show saferam` (whitelisted commands) as text. This does not replace the double backup.
- J12 console: record the whole start-up **before** typing anything. Errors and the identification lines ("Hardware: SU..", "Switches: KBD..", "Smart card scanner type:", IM board) only appear at start-up. Expected: SUCF, KBD 1Bh, 1840, IMDB (reports 56, 57, 59).

## Block 1: observe (15 min)

1. Film the panel in slow motion from power-on for 5 minutes. Note which LED blinks (**Ready or Wait**) and how many times.
2. Photograph the DIP switches, SW7, J13-J16 silkscreen, the CPU pin-1 corner and J18 (front and back). Touch no switch: changing the scanner-ID value erases stitching and calibration.

## Block 2: passive measurements, power off (20 min)

1. J18 under a loupe: dark terminals, deformed plastic, cracked solder. Continuity of the GND pins against pad GND5 to confirm orientation.
2. Resistance of each rail to ground (+5, +3, 5V_CAM, 12V_CAM): look for a short.
3. The element between 5V_CAM and +5: diode mode both ways plus low-ohm reading. A resistor or ferrite reads both ways; a diode only one.

## Block 3: oscilloscope at start-up (60 min, Mac disconnected)

Probes 10x, DC, short ground spring on GND5. CH1 = 5V_CAM (trigger, single, rising ~2 V, 10-20 % pre-trigger), CH2 = +5, CH3 = +3, CH4 = 12V_CAM, 5 V/div, 20 ms/div. Capture **10 good and 10 bad starts**, save each screen as B01..B10 and R01..R10.

Log per start: rise time 10-90 % of 5V_CAM, delay of +3 and +5 relative to 5V_CAM, ripple (mVpp), minimum dip and on which rail, monotonic or not, started or not.

Heuristic criteria (adjust after seeing the good ones): a bad start shows a step, plateau or setback larger than ~100 mV on the ramp; a post-nominal dip larger than ~3 % (~150 mV on +5); a different rail order; a much slower ramp. Compare bad against good: a clear difference matters more than the absolute value.

Optional: CPU RESET (386EX RESET is active **high**). **RESET = 110, CLK2 = 115** (report 82, Intel datasheet 272420-007, fig. 2 and table 1 agree; the one-pin shift came from a PDF-to-text conversion error). Confirm by continuity with the board off: on the 100–132 side, only 100, 116 and 130 go to ground and only 109, 121 and 127 to the supply rail; CLK2 goes to the 50 MHz oscillator. Valid high from 4.2 V, valid low up to 0.8 V. A reading between 0.8 and 4.2 V with the board powered is suspicious in itself. The pin-1 corner of IC2 was inferred, not seen. Do not probe the 0.635 mm pitch pins directly; measure on a capacitor, resistor or via of the trace.

Optional: PSU minimum load, with the PSU **outside** the scanner: 2.5 Ω 25 W on 5 V and 56 Ω 10 W on 12 V, a few minutes at a time.

## Block 4: cameras and cleaning (30 min)

1. Note which cable goes to which header; photograph both ends; mark conductor 1.
2. Clean both sides of the glass and the white background with neutral detergent on a lint-free cloth. **Never solvent** (it dissolves the glass mask ink). Look at the lamp.
3. Do not open or clean the camera or CCD. Do not move camera screws.
4. Swap the cables J13 ↔ J14 (power off): see whether 30-141 moves to 30-140. Test only, then restore.
5. Continuity of the 40-conductor IDC cable, flexing near the connectors.
6. Do not swap cameras between slots.

## Block 5: FireWire on macOS (30 min, scope disconnected)

Boot macOS (not Boot Camp). Scanner off. Connect the cable to the Mac, then to the scanner, then power the scanner and wait for the panel to settle.

```
system_profiler SPFireWireDataType > ~/fw_profiler.txt
ioreg -r -c IOFireWireDevice -l -w0 > ~/fw_device.txt
ioreg -r -c IOFireWireUnit -l -w0 > ~/fw_unit.txt
ioreg -l -w0 | grep -i -E "SBP2|SBP-2|Login|LUN|Target" > ~/fw_sbp2.txt
ioreg -l -w0 | grep -i -E "0x?8c3|2243|609e|24734|10483|66691|104d8|68824" > ~/fw_values.txt
```

Repeat the profiler after power-cycling the scanner with the cable connected. Expected: vendor `0x0008C3`, Unit_Spec `0x609E`, SW_Version `0x010483`, Cmd_Set `0x0104D8`, S100.

| Result | Meaning |
|---|---|
| Nothing appears | No remote node: cable, PHY, IM board or scanner |
| Appears with the right values | PHY, link and ROM are good; Code 10 is above that layer |
| Disappears and returns every ~20 s (run `ioreg` 3 times, 10 s apart) | The scanner issues bus resets on its own for lack of commands: firmware reset loop confirmed |
| Wrong values or unstable ROM | ROM or firmware defect |

**Correction (report 34, 6 Dec):** macOS only performs the SBP-2 login when a driver asks for it, and there is no driver for a scanner. A missing LUN in `ioreg` therefore means nothing. Only Linux tells whether login works.

## Block 6: Linux live (only if the Mac enumerates or is ambiguous)

The test Mac is the **white iMac** (confirmed 6 Dec). White Intel iMacs have 32-bit EFI: use an i386 image (Ubuntu 16.04 i386) on DVD or USB, or legacy boot via Boot Camp (hold Option at power-on). The live image lacks `sg3-utils`: run `sudo apt install sg3-utils lsscsi` with internet before powering the scanner, or bring the .deb files on a USB stick. Confirm the 6-pin FireWire port first.

```
sudo modprobe firewire-ohci; sudo modprobe firewire-sbp2
sudo dmesg -C            # power the scanner, wait 20 s
sudo dmesg > fw_dmesg.txt
ls /sys/bus/firewire/devices/
sudo xxd /sys/bus/firewire/devices/fw1/config_rom | head -20
lsscsi -g
sudo sg_inq /dev/sgN; sudo sg_turs /dev/sgN; sudo sg_requests /dev/sgN   # read-only
```
`sg_requests` returning **sense key 4** (hardware error) while login and `sg_inq` succeed confirms H4: the scanner is latched in an error and Code 10 comes from it, not from the PC (report 03 §4.6). Run it while the J12 console is recording.
Login OK with a `/dev/sgN` = scanner fine, problem is Windows. Enumerates but login fails = scanner state or SBP-2. Does not enumerate = hardware. **No WRITE BUFFER or SEND DIAGNOSTIC.**

## Decision table

| You see | Conclusion | Next |
|---|---|---|
| Bad starts with slow ramp, dip or different rail order | PSU or contact | Measure mV drop on J18; reflow J18 pins; minimum load; capacitor ESR |
| RESET falls before +5 reaches 4.5 V | Reset without power-good | Find the reset generator |
| Good and bad starts identical | Intermittent contact or coincidence | Repeat while wiggling the plug, and with the ATX |
| Wait 2x | Light profile (30-141) | Cleaning, lamp, then Scanner Maintenance |
| Ready 2x | Camera board or CB FPGA | Cable swap, 5V_CAM and 12V_CAM |
| Mac enumerates and Linux logs in | Scanner is fine | Focus on Windows and drivers |
| Mac does not enumerate | Hardware: cable, PHY, IM, J21 | Measure TPBIAS; compare with the second IMDB |

## Bring back

Scope screens and the table, the panel video (or LED and count), the four `fw_*.txt` files, the Linux `dmesg`, and macro photos of J13-J16, the CPU pin-1 corner, J18 (both sides) and the electrolytic next to J22 on the PSU.
