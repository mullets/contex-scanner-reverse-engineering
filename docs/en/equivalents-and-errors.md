# Equivalent scanners and what is known about the two faults (5 Dec 2026)

Portuguese (main): [equivalentes-e-erros.md](../pt-BR/equivalentes-e-erros.md)

Summary of reports [research/psu/04](../../research/psu/04-contex-scanner-psu-reports.md) and [research/psu/10](../../research/psu/10-firewire-and-supply-noise.md), plus the 5 Dec round searching other brand names.

> **Correction (5 Dec, afternoon):** the 2.9 V reading on 3.3 V is old (2024 Copytechnet thread, before trimming). On 4 Dec, with the original PSU on a good start, the main board read **+3 = 3.23 V, 5V_CAM = 5.27 V, +5 = 5.03 V, 12V_CAM = 12.19 V**, all within the manual's limits ([test log](../../docs/en/hp815mfp-test-log.md)). So the DC level does **not** explain Code 10 or the camera error. Still open: ripple and fast dips (scope only), drop to the camera boards (not measured), and the ATX supply, which gave +3 = 3.16 V and 5V_CAM = 4.98 V (below limits).

## Relatives of the scanner (corrected 5 Dec, report [09](../../research/equivalentes-erros/09-ingles-rebrands.md))

- **Correction:** the Contex Cougar 36 / Vidar Atlas 36 (GB67D) is **not** our scanner: it has only USB 1.1 and SCSI, no FireWire. "GB" in GB67M does not prove equivalence. The HP 4200 is GC67M, and GC67D is the Chameleon 25.
- FACT: only "Tx" and "XL" models use the FireWire board (IMDA): Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40, Magnum XL 54.
- DEDUCTION: the 815mfp's closest relative is the Tx family (technicians name Chroma Tx 40 or Crystal Tx 40). SUCF01 and IMDB01 are not in Contex tables, so they are probably HP-only. A Vidar/Contex IMDA board may not fit directly.
- FACT: Contex sold under HP, Vidar, Ideal, Océ and GTCO/CalComp. KIP used Graphtec scanners.

| HP name | Code | Note |
|---|---|---|
| HP Designjet 815mfp | GB67M | ours; ID switch `00011011` |
| HP cc800ps | — | ID switch `00011000` |
| HP Scanner 4200 | GC67M | ID switch `00100101` |

| Contex / Vidar relative with FireWire | Code |
|---|---|
| Cougar Tx 36 / Vidar Atlas P36 | GK67D |
| Chameleon Tx 36 / Vidar Select P36 | GL67D |
| Premier Tx 36 / Vidar Select MP36 | GM67D |
| Chroma Tx 40 / Vidar Atlas 40 | GE67D |
| Crystal Tx 40 / Vidar Select 40 | GF67D |

- **Mind the ID switch** (FACT, HP and Contex manuals): the ID DIP switch on the operator panel tells the scanner which model it is. If it changes, stitching and calibrations are wiped at the next start. An undefined value gives "Invalid Scanner ID" (Ready blinks 3 times). Photograph it before panel or board work and do not change it.
- FACT: the Contex service area is password-protected; access can be requested via "Restricted support" or a distributor. Known bulletins for this family (TSB/001-004) cover camera, lamp and ATAC; none is about the PSU or FireWire.

## Fault 1: the PSU does not start reliably

| Known | Type |
|---|---|
| The PSU is a Mean Well PPQ-1003D (HP part Q1278-60072), listed in the Contex manual addendum | FACT |
| A Copytechnet technician calls these scanners' PSU poor and says to replace it first when starting is hard | REPORTED |
| A 2023 case (815mfp) only started after re-plugging the main-board power, like ours; no published outcome | REPORTED |
| In the Copytechnet thread on this unit: 5.3 V read 5.5 V (adjusted) and **3.3 V read 2.9 V**, outside the manual window (±0.1 V) | REPORTED (owner's measurement) |
| A Spanish repair shop lists random or temperature-dependent start as a typical PPQ-1003-R4 fault in the HP 815mfp | REPORTED |
| Candidate causes: marginal start circuit, minimum load on 5 V, latched over-voltage protection | DEDUCTION (reports 11-14) |

## Fault 2: FireWire Code 10 (name shows, yellow exclamation mark)

| Known | Type |
|---|---|
| The Contex user guide (same WIDEsystem family) says: if the scanner was connected before WIDEsystem was installed, it shows in Device Manager with a yellow error icon. Fix: remove the entry, shut everything down, install WIDEsystem, then connect | FACT (Contex manual) |
| The original PC has both HP software 3.0.1 **and** Contex WIDEsystem installed. Two driver packages for one device can conflict | DEDUCTION, to test |
| The IMDB board's FireWire chip (TSB43AA82A) runs on 3.3 V. At 2.9 V it may answer short packets (name shows) and fail the rest | DEDUCTION, consistent with the symptom |
| Windows 7 rewrote the FireWire stack and broke older devices; Kodak says to switch to the "legacy" driver | FACT (Kodak), relevant for tests on Windows 7 or newer |
| A healthy 815mfp only worked on its original Windows 2000 PC | REPORTED |
| For "no scanner found", HP points to the FireWire cable or the interface board | FACT (HP) |

## What to do, in order

Full plan with sources: [research/equivalentes-erros](../../research/equivalentes-erros/README.md).

1. Photograph the operator-panel ID switch and do not change it.
2. On the original PSU, lower 5.3 V (SVR1) to 5.25–5.30 V and measure 3.3 V. If 3.3 V stays below 3.14 V, the trimmer cannot fix it: the mag-amp regulator is faulty or the rail is overloaded.
3. On a failed start, check whether the BT169D thyristor fired (latched OVP).
4. Minimum-load test: 2.5 Ω/25 W on 5.3 V and 56 Ω/5 W on 12 V.
5. Fix 3.3 V (low-cost solution) and confirm 3.25–3.35 V at J18 and on the IMDB board. The FireWire chip needs at least 3.0 V.
6. On the PC: confirm Windows 2000 SP4; check the FireWire card chip (TI or NEC good, VIA bad); connect everything and power the PC last; remove the scanner from Device Manager and keep only one driver package (HP 3.0.1 or WIDEsystem); if needed, delete UpperFilters/LowerFilters after backing up the registry.
7. If Code 10 persists, capture on Linux with `firewire_ohci debug=3`.
