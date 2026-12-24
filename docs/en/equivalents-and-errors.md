# Equivalent scanners and what is known about the two faults (5 Dec 2026)

*Translated from [docs/pt-BR/equivalentes-e-erros.md](../pt-BR/equivalentes-e-erros.md) (re-translated 24 Dec 2026).*

> **Update, Dec 2026:** both faults are now solved in practice. Code 10 was the FireWire speed — the scanner does not answer at S400 ([how we solved it](firewire-code-10-how-we-solved-it.md)); the start-up fault went away with an ATX supply in place of the PPQ-1003D. See [status, Dec 2026](hp815mfp-status-2026-12.md).

Summary of what was already in reports [research/psu/04](../../research/psu/04-contex-scanner-psu-reports.md) and [research/psu/10](../../research/psu/10-firewire-and-supply-noise.md), plus the 5 Dec round with other brand names.

> **Correction (5 Dec, afternoon):** the 2.9 V on 3.3 V is an old measurement (Copytechnet thread from 2024, before adjustment). On 4 Dec, with the original supply on a good start, the main board measured **+3 = 3.23 V, 5V_CAM = 5.27 V, +5 = 5.03 V, 12V_CAM = 12.19 V**, all within the manual's range ([test log](../pt-BR/hp815mfp-registro-de-testes.md)). So the mean voltage does **not** explain Code 10 or the camera error. Still open at the time: ripple and fast drops (only an oscilloscope shows them), the drop to the camera boards (not measured) and the ATX supply, which gave +3 = 3.16 V and 5V_CAM = 4.98 V (below range).

## Relatives of the scanner (corrected on 5 Dec, report [09](../../research/equivalentes-erros/09-ingles-rebrands.md))

- **Correction:** the Contex Cougar 36 / Vidar Atlas 36 (GB67D) is **not** our scanner: it only has USB 1.1 and SCSI, no FireWire. The letters "GB" in GB67M do not prove equivalence. The HP 4200 is GC67M, and GC67D is the Chameleon 25.
- FACT: only the "Tx" and "XL" models use a FireWire board (IMDA): Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40, Magnum XL 54.
- DEDUCTION: the closest relative of the 815mfp is the Tx family (technicians cite the Chroma Tx 40 or Crystal Tx 40). The SUCF01 and IMDB01 boards do not appear in Contex's tables, so they must be HP-only. A Vidar/Contex IMDA board may not fit directly.
- FACT: Contex sold under the HP, Vidar, Ideal, Océ and GTCO/CalComp brands. KIP used Graphtec scanners.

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

- **Beware of the ID switch** (FACT, HP and Contex manuals): the ID DIP switch on the operator panel tells the scanner which model it is. If it changes, the scanner erases stitching and calibrations at the next start. An undefined value gives "Invalid Scanner ID" (Ready blinks 3 times). Photograph the switch before touching the panel or a board, and do not change it.
- FACT: Contex's service area (service guides, bulletins) is password-protected. Access can be requested through the "Restricted support" page or a distributor. The known bulletins for this family (TSB/001 to 004) cover camera, lamp and ATAC; none is about the supply or FireWire.

## Fault 1: the supply does not start properly

| What is known | Type |
|---|---|
| The supply is the Mean Well PPQ-1003D (HP part Q1278-60072), listed in the Contex manual's addendum | FACT |
| A Copytechnet technician says these scanners' supply is bad and should be replaced first when starts are difficult | REPORT |
| A 2023 case (815mfp) only started after replugging the main-board power, like ours, with no published outcome | REPORT |
| In the Copytechnet thread about this unit: 5.3 V was at 5.5 V (adjusted) and **3.3 V at 2.9 V**, outside the manual's range (±0.1 V) | REPORT (owner's measurement) |
| A Spanish repair shop cites random or temperature-dependent starting as a typical fault of the PPQ-1003-R4 in the HP 815mfp | REPORT |
| Candidate causes: start-up circuit at the limit, minimum load on 5 V, latching of the over-voltage protection | DEDUCTION (reports 11 to 14) |

## Fault 2: FireWire with Code 10 (the name appears, with a yellow exclamation mark)

| What is known | Type |
|---|---|
| The Contex user guide (same WIDEsystem family) says: if the scanner was connected before installing WIDEsystem, it shows in Device Manager with a yellow error icon. Fix: remove the entry, switch everything off, install WIDEsystem and only then connect | FACT (Contex manual) |
| The original PC has HP software 3.0.1 **and** Contex's WIDEsystem installed. Two driver packages for the same device may compete for it | DEDUCTION, to be tested |
| The IMDB board's FireWire chip (TSB43AA82A) runs on 3.3 V. With 3.3 V at 2.9 V, it could answer short packets (the name appears) and fail the rest | DEDUCTION, consistent with the symptom *(later ruled out: the cause was speed)* |
| On Windows 7 the FireWire stack was rewritten and broke old devices; Kodak advises switching to the "legacy" driver | FACT (Kodak), applies to tests on Windows 7 or newer |
| A healthy 815mfp only worked on the original PC with Windows 2000 | REPORT |
| For "scanner not found", HP advises replacing the FireWire cable or the interface board | FACT (HP) |

## What to do, in order (plan of 5 Dec)

The full plan, with sources, is in the synthesis of the search in ten languages: [research/equivalentes-erros](../../research/equivalentes-erros/README.md).

1. Photograph the operator panel's ID switch and leave it alone.
2. On the original supply, lower 5.3 V (SVR1) to 5.25–5.30 V and measure 3.3 V. If 3.3 V stays below 3.14 V, the trimmer does not correct it: the fault is in the mag-amp regulator or it is overload.
3. On a start that fails, check whether the BT169D thyristor fired (latched over-voltage protection).
4. Do the minimum-load test: 2.5 Ω/25 W on 5.3 V and 56 Ω/5 W on 12 V.
5. Fix the 3.3 V (cheap solution) and confirm 3.25–3.35 V at J18 and on the IMDB board. The FireWire chip needs at least 3.0 V.
6. On the PC: check it is Windows 2000 SP4; see the FireWire card's chip (TI or NEC is good, VIA is bad); connect everything and switch the PC on last; remove the scanner from Device Manager and leave only one driver package (HP 3.0.1 or WIDEsystem); if needed, delete UpperFilters/LowerFilters, with a registry backup.
7. If Code 10 continues, capture on Linux with `firewire_ohci debug=3`. *(This is what eventually exposed the cause.)*
