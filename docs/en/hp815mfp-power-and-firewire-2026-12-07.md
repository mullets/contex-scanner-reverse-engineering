# HP 815mfp — power and FireWire controller: review of 7 Dec 2026

*Translated from [docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). Historical: Code 10 was later solved by forcing S100 ([how we solved it](firewire-code-10-how-we-solved-it.md)); power was not the cause.*

**Status: documentary research and test plan. No new bench test was run in this review.** The physical results remain those of the [test log](../pt-BR/hp815mfp-registro-de-testes.md). Rafael's hypothesis — that the supply harms or damaged the FireWire — had experimental priority, without being treated as a closed diagnosis.

Primary sources and applicability limits: [documentation consulted](../../research/firewire/2026-12-07-fontes-ti.md).

## 1. What we know and what still needs separating

| Existing observation | Interpretation the data allow |
|---|---|
| The PPQ-1003D has trouble starting; an ATX started in an earlier test | A power/start-up problem deserves investigation. The swap also changes ramp, contacts and sequence; on its own it does not identify the faulty component. |
| The ATX had rails below the scanner manual's range | It was not a proven-correct reference to clear power as the cause of Code 10. |
| IMDB detected, FireWire identification readable and self-ID with two nodes | Partial communication exists. That does not certify every path of the controller nor the stability of the supply. |
| 3.17–3.30 V swing on the multimeter, before fixing to the chassis | A deviation from the scanner's range is recorded. It is not a high-frequency ripple measurement. |
| After fixing, 3.20–3.35 V was reported | The recorded range still spans 150 mV. Without comparable method, duration and oscillogram, it does not show reduced variation or absence of noise. |
| No accepted login appears in the status and trace consulted | Does not show that the computer never transmitted an attempt. Observation from the host side is missing. |

Three different scenarios: **reversible fault due to power**, **earlier permanent damage** and **independent fault in logic/firmware/host**. A clean supply that does not fix it weakens the first scenario; it does not exclude the second.

## 2. Chip documentation that changes the next tests

The full TI manual **TSB43AA82/82I, April 2004**, was consulted on a mirror, including tables and figures. Do not confuse it with the SLLA205 summary of the **82A**, nor assume full compatibility with the **82A-EP** used in the earlier analysis. Check marking and package on both IMDBs before using pinouts.

Factual summary of the manual [T1], with PDF pages:

| Item | Specification / location |
|---|---|
| VCC | 3.0–3.6 V; §14.2, p.141 |
| Absolute maximum VDD | 4 V; §14.1, p.141; not an operating voltage |
| XRESETP | minimum power-on reset 2 ms; §14.2, p.142 |
| TPBIAS | 1.665–2.015 V under the specified condition; §14.3.1, p.142 |
| Core | 1.8 V on PWTST; regulator controlled by /EN; §1.4.5–6, p.17 |
| External 1.8 V | start after 3.3 V reaches 2.5 V; on the way down, fall first; §12.6, p.135–136 |
| Return from power-down | own sequence, fig. 12-6 and table 12-1, p.134–135 |

The chip's range does not replace the scanner's narrower range (3.3 V ±0.1 V, per the manual already cited in the project). **The main board's APEX_SUP is not a measurement of the FireWire controller's core.** The PWTST decoupling still needs locating, and how the IMDB uses /EN. Do not apply an external supply to PWTST.

TI's reference note [T2, §3.1 and appendix A] also covers the chip's power, reset and support. For our board, the proposal is to map, unpowered, 3.3 V input → contact/connector → filter → digital/analogue/PLL decoupling. The reference schematic is not Contex's schematic.

## 3. Errata and electrical faults: criteria to recognise them

**Documentary FACT [T3]:** SLLZ012 covers TSB43AA82 and TSB43AA82A and describes a rare PHY lock-up when the pair is disconnected/switched off during transmission. The signature involves a bus reset without self-ID completing; recovery requires a full PHY reset. The [identification of the borrowed board](../../hardware/ids-placas-vagner.md) already records revision 3h from the console. Check our own board and the correspondence between revisions and erratum fixes; the number 3h alone does not prove applicability.

**DEDUCTION for this case:** a valid self-ID with two nodes weakens this erratum as the explanation of that moment. It does not prove that the PPQ causes the lock-up nor that there was damage. Compare logs after a full power-off with logs of a session that degraded; do not provoke hot-plug to reproduce it. Do not apply a manual reset pulse or copy the register workaround before validating the board's revision, pinout and implementation.

**Documentary FACT [T4]:** TI describes damage from connecting the cable's power/data before the ground return, the late-Vg event. **Proposal:** check shield, Vg and signal return separately, without assuming they must all be a direct short. Compare both physical ports and the oxidised connector with everything off; change ports only with equipment off. Do not attribute this mechanism to the internal supply without evidence of the electrical path.

## 4. Could the empty J5 connector be a console of its own?

**Rafael's question, 7 Dec.** The [existing photo of J5](../../hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg) was inspected. It shows a long connector position with dozens of staggered pads/holes, next to crystal X2. It does not look like the main board's three-pin J12.

**Earlier DEDUCTION maintained:** the shape, together with the empty IC3 position and the existence of the sister IMDA board with SCSI, favours the hypothesis of an **unfitted optional SCSI connector**. It is not a confirmed pinout and does not show that fitting just a connector would enable SCSI. The close-up photo of J5 is not enough to map all the traces.

The manual [T1, §1.4.2/1.4.4, p.15–16] describes a microcontroller bus and manufacturing test signals; it documents no console UART of the TSB43AA82. **This does not exclude a test connector on the board**, nor a UART of another component. To prove a second console, the component providing TX/RX must be found; to prove JTAG, identify the device and signals, not just count pins.

Proposed next test, everything off: photograph both sides and identify the exact silkscreen; number pads from the pin-1 reference, mark GND by continuity and trace the other signals to IC3/the fitted IC. If the traces end mainly on the missing IC3's pads, that favours an optional interface. If they go to another fitted component, identify its datasheet first. **Do not connect RS-232, USB-TTL or JTAG to J5 by trial.** If the connector Rafael saw is another J, this conclusion does not automatically apply.

## 5. Proposed bench order

### Step A — preserve the configuration and map the points

1. Photograph and identify SUCF00/SUCF01, own/borrowed IMDB, versions, original panel, DIPs, cables and grounding. Do not change these variables during the supply comparison.
2. Preserve existing backups. Before another board/firmware swap, record the risk of boot rewriting the PMB because of format or panel key. Text from `show pmb`/`show saferam` is useful, but is not a full binary calibration dump.
3. Off and without FireWire/USB: inspect J18, J21, the IMDB's supply, oxidation, solder joints and decoupling. Compare resistance to GND on both boards; do not read an isolated resistance as condemning the chip.
4. Locate accessible points on the 3.3 V, PWTST, /EN, XRESETL and XRESETP nets by continuity. Prefer pads/capacitors to IC legs. Do not reuse numbering from another variant/package.

### Step B — measure where the power arrives

On the secondary, record at the supply, at J18 and at the IMDB's +3.3V_A1: DC voltage, observed minimum/maximum, normal/failed start and load condition. Measure the drop on the positive path **and** on the return. A localised drop points to contact, wire, solder or filter; a bad supply output also points to the PPQ. Record the instrument and ground reference.

Capture starts of 3.3 V and 5V_CAM and, once mapped, PWTST and resets. Look for plateaus, dips and reset release while the supply is still unstable. The DSO152 has **one channel, 200 kHz and 2.5 MS/s** [I1]. Separate captures do not measure the relative sequence simultaneously. For that, use an instrument with two or more channels; do not turn screens of different starts into exact timing.

The DSO152 is useful for ramps and slow drops. It does not certify absence of fast spikes, jitter or wideband ripple. The ESP32 does not replace that measurement either. Do not probe the crystal to try to measure 24.576 MHz with the DSO152. For clock, use appropriate equipment, considering probe loading [T5]; for ripple, record effective bandwidth, coupling, attenuation and short ground. Absence of a visible defect on a limited instrument must be recorded as an **inconclusive test for fast events**.

Do not probe the TPA/TPB differential pairs with an ordinary probe's ground clip. Check the instrument's ground references and USB power before combining oscilloscope, console and FireWire computer.

### Step C — A–B–A comparison

Only after checking the alternative supply assembly with a test load and adequate protection:

| Condition | Supply | Rest of the set |
|---|---|---|
| A1 | Original PPQ | Same boards, firmware, cables, host, port, panel and fixing |
| B | Reference checked under load | Same set |
| A2 | Original PPQ | Same set |

Start with five starts per condition as screening, noting each result; expand if there is intermittency. This number is not a statistical reliability criterion. Switch off completely and confirm the rails have dropped, considering possible power through the cable, before each change. Do not remove J18 while energised.

**Do not power only the IMDB with two supplies simply connected in parallel.** The return map, possible power through FireWire and paths through the J21 signals are missing. Local injection is deferred until rail isolation and absence of backfeed are shown. Prefer a reference for the whole set, within the necessary ranges and capacity.

The DC-DC module supply remains an **unvalidated proposal**. A TVS and a fuse do not by themselves guarantee protection of the logic against a continuous converter failure; see the [plan correction](cheap-psu-solution.md#protection). Do not use the scanner as the first test load.

### Step D — observe host and scanner in the same attempt

On Linux with a FireWire controller, save the kernel version, devices and messages before/after the attempt. Do not install a disk driver over the scanner or mount any device. Example of an initial capture:

```sh
uname -a > fw-kernel.txt
lspci -nnk > fw-pci.txt
modinfo firewire_ohci > fw-ohci-module.txt
sudo modprobe firewire_sbp2
sudo dmesg -wT | tee fw-live.txt
```

Stop the capture with Ctrl+C after the test and keep the matching J12 console log. Do not clear `dmesg`: preserve earlier context. If the module exposes the `debug` parameter, check `modinfo`/`/sys/module/firewire_ohci/parameters/debug` before using it; the v6.12 code [L2] already marks it obsolete since v6.11. Do not assume that parameter on every kernel, nor unload the controller on a system with other active devices. Tracepoints, when needed, should be chosen among the events available on that kernel.

| Result on the host | Proposed interpretation, not an automatic diagnosis |
|---|---|
| Management write fails | Investigate address, transport response, cable, power and controller |
| ORB response timeout | Correlate with rcode and trace; does not by itself prove a dead IRQ or stopped firmware |
| SBP-2 error response | The target answered; interpret the status before replacing parts |
| Login and INQUIRY succeed | Basic transport works in that condition; does not certify cameras, scanning or all the electronics |
| Irregular reset correlated with a rail drop | Reinforces power/physical layer |
| Roughly periodic reset | Compare with the timer expected in the firmware; periodicity alone does not identify the cause |

The error paths come from Linux v6.12 code [L1]. `ack_pending` alone is not a conclusion of success: the transaction's response still needs checking. A login missing on the console does not replace a host capture.

## 6. Registers: observation without consuming FIFOs

Only after checking the chip identification and the I/O map already documented in [analysis/links/03](../../analysis/links/03-firewire-imdb-sbp2.md#11-regra-de-endereçamento). The list below **was not added to the console's whitelist**. Addresses are the chip's; use the firmware's map for the two 16-bit words, without writing.

| CFR offset [T1, §3.4] | Proposed snapshot |
|---|---|
| 00h | Version/Revision |
| 08h | Control |
| 0Ch / 10h | Interrupt / mask |
| 24h | Bus reset / self-ID |
| 38h | MRF status |
| 44h / 48h | ORB control / Management Agent |
| 60h / 64h–6Ch | Transaction control / status |

**Limits of inference:** the firmware services and clears interrupts. An AgntWr bit at zero in a late snapshot does not prove there was never a write. The two halves are read at different instants; a dynamic register can change between reads. Do not write to clear flags. Do not read the FIFO **data** ports (80h/84h/88h), nor FCh, to "inspect": those reads may consume data or advance access. A status read is not the same operation.

**Unit check:** the firmware records Management Agent = `0x00004000` at 48h; that field is in **quadlets**, per [T1, §3.4.18]. The corresponding address is `FFFF F000 0000h + 4 × 4000h = FFFF F001 0000h`, not `FFFF F000 4000h`. Also compare with the Config ROM entry `54004000`. Do not make manual writes to that address: the SBP-2 stack should make the attempt.

## 7. CRC and conclusion criteria

**Offline check run on 7 Dec:** the [CRC tool](../../tools/firewire/CRC-LEIAME.md) recomputed the four complete blocks of the public log: root 0F09, unit EB10, leaves FAD7/B260, all match. The header was marked incomplete, without fabricating the omitted GUID fields. Seven automated tests passed, including corruption and snapshot separation. This validates that file analysis; it is not a physical test nor a diagnosis of Code 10.

Preserve the binary Config ROM dump seen by the **host** and compute the CRC in an offline tool, including all quadlets covered by the length. The public logs omit 0Ch/10h (GUID); so they do not allow fully reproducing the claimed header CRC. Blocks whose data are complete can be checked. Do not fill the omitted GUID with zeros and present it as the real CRC.

The earlier static analysis used package `6G_1094`, while the logs identify Executable `1335`. The relation/identity of the analysed binary with the installed image must be shown before attributing every inferred detail to the installed routine.

Compare the ROM with another working unit on the same version and, if needed, another documented version. Do not fix/reflash firmware because of the CRC hypothesis before a backup and a test showing its relevance.

| New evidence | Conclusion allowed |
|---|---|
| B works, A1/A2 fail, other variables controlled | Strong evidence of a reversible fault associated with the original supply |
| B fails with rails and reset checked | Weakens a reversible fault; earlier damage and other causes stay open |
| Correct supply at J18, bad power only next to the chip | Prioritise path, filter, decoupling or local load |
| Login works, stitching error remains | Treat communication and optics/calibration as separate fronts |

Fill in the [bench matrix](../../research/firewire/matriz-bancada.csv). Empty fields mean **not measured**, never zero. No row was filled in as a result of this review.

## Original English summary (from the Portuguese file)

This is a documentary review and an unexecuted bench plan. Prioritize a controlled original/reference/original PSU comparison, with the same boards and firmware. Existing ATX tests did not establish a clean, in-spec reference. Distinguish reversible supply trouble from prior permanent damage. Check local power paths and reset, not just the PSU output. Enumeration and an absent console login are limited observations. The documented scope cannot exclude fast noise. Use host-side SBP-2 diagnostics alongside serial logs, preserve calibration before board/firmware changes, and do not inject a second supply into the interface without mapping backfeed paths. Source links and applicability limits are in the companion source list.
