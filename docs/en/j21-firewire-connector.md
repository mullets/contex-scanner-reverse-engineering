# Connector J21 (main board ↔ IMDB FireWire board): what is proven and what to test

*Translated from [docs/pt-BR/j21-conector-firewire.md](../pt-BR/j21-conector-firewire.md).*

> **Update, Dec 2026:** Code 10 was not a J21 fault; it was the FireWire speed ([how we solved it](firewire-code-10-how-we-solved-it.md)). Vagner's borrowed IMDB did have a bad contact on J21 (flipped D8 bit), found on 15 Dec.

Created on 7 Dec 2026, 21:40, at Rafael's request. Brings together analysis/links/01 and 03, research/noite-2026-12-06/39-j21-captura.md and that day's tests.

## New report (Vagner, through Rafael, 7 Dec)
[report] Vagner's scanner switched on and communicated normally. It sat unused for a while. When switched on again, the panel showed the same problem as ours.
[fact, Rafael, 21:38] Vagner's problem after sitting idle was the **scanner not starting** (like ours), not Code 10.
[to confirm with Vagner] How long it sat and where (humidity). After it managed to start, did his FireWire communicate again?
[deduction] A **start-up** fault that appears after sitting idle points first to the **supply**: electrolytic capacitors in the start-up and auxiliary supply circuits lose capacitance or start leaking. This fits Kiran's "notoriously bad" supply and "replugging J18" (research/equivalentes-erros/07 and 08). Contact oxidation (J18, J21) is the second cause.
[fact, Rafael, 21:40] When Vagner's scanner managed to start, FireWire communicated with the panel: he used the scanner.
[deduction] On Vagner's scanner, the start-up fault and working FireWire coexisted. So a supply with a **start-up** problem is not enough, on its own, to cause Code 10. There could still be noise or a drop only our supply has: only the oscilloscope can show that.
[deduction, important] Vagner's set (SUCF01 main board with FPGA 0026, IMDB, panel PC, his firmware) is a **reference that worked with FireWire**. Useful data from him: the firmware version at boot (Executable / build), the WIDEsystem and Windows versions on the panel, and the DIP switches.
[deduction] This report reinforces the supply as the cause of the **start-up** fault. On its own it does not show that the supply causes **Code 10**: for that, we would need to know whether Vagner's FireWire worked after the scanner started.

## What goes through J21
[fact, links/01 and 03] Through J21 go: the CPU I/O bus (CS0#, 0x1000–0x17FF, 16-bit, D0–D15, low addresses, RD#/WR#), interrupts INT4 (IRQ 8, slot 1) and INT1, DMA (DRQ0/DACK0#), reset and, per the manual's diagram (Fig. 3-13), a "DMA1" line with a 49.152 MHz clock on the 1394 side.
[fact, map 06] On the main-board side, the bus passes through IC36 (CPLD "SUC.006-1") and buffers IC15/IC16/IC45 (LCX16245) and IC40 (LCX16374) before J21.
[deduction] The IMDB plugs straight into J21, without a cable, and is held by 3 screws.

## What that day's tests already proved about J21
| Line / function | Proof | Status |
|---|---|---|
| D0–D15, addresses, CS0#, RD#/WR# | boot "TSB43AA82 found" without error 60-85 (walking 1 on the registers) and consistent `inw reg` | **working** [fact] |
| Interrupt INT4 | the console prints "pfi1 bus reset ... of 2 nodes" when the PC is switched on (test log, lines 76 and 153) | **working** [fact] |
| Chip reset (bit in the CPLD) | chip restarts and answers at boot | **working** [fact] |
| DMA (DRQ0/DACK0#), INT1, "DMA1"/49.152 MHz clock, bulk data interface | none of that day's tests exercise them | **not proven** |

[deduction, the most useful of this analysis] Register reads do not exercise the DMA lines, INT1 or the bulk data path. If one of them is oxidised or open (at J21, on the IMDB or on the "dead trace" of your board), the chip would be detected, the bus would be seen and the Config ROM read, and still something later would fail. **Caveat:** the SBP-2 login itself is small and, according to the studies (links/03 §4), goes through the registers, not DMA. So this better explains a failure **after** login than no login. Not proven.
[fact] The symptom happens with **both** IMDBs on **your** main board. [deduction] This points more to the main-board side of J21 (pins, buffers, IC36, trace) or to something common to both (supply, PC, firmware) than to a specific IMDB.

## Plan (cheapest and risk-free first)
Everything off and the supply unplugged, unless stated.
1. **Inspection with a loupe and photos**: both sides of J21 on your board and the connector of both IMDBs. Look for verdigris (green/white), bent or sunken pins, cracked solder on the J21 pins and residue between pins. Send the photos.
2. **Cleaning**: 99% isopropyl alcohol and a soft brush on both sides. Let it dry. Plug and unplug the IMDB 3 to 5 times to scrape off oxidation. Screw the IMDB at the 3 points (grounding).
3. **Repeat the Code 10 test** after cleaning, with the console logging and the readings from the guide `firewire-teste-pelo-console.md` right after "Enable".
4. **Continuity of the unproven lines**: with the IMDB out, from the CPU pin (DRQ0 = 117, DACK0# = 128, INT1 = 82; pins in links/01) to J21, through the buffers. Needs the J21 pinout first (table to do: photograph J21 from the front, count the pins and find pin 1).
5. **Swap main boards**: your IMDB on Vagner's SUCF01, after its FPGA 40-76 problem is solved (or just to see FireWire, without cameras). If Code 10 disappears, the fault is on your main board's side.
6. **2-channel capture** (research 39): the chip's XINT and the CPU's INT4 during "Enable". Only after steps 1–5.

## Do not
- No sandpaper or abrasive erasers on the gold contacts.
- No plugging or unplugging the IMDB with the scanner on (hot-swap only the FireWire **cable**).
- No bridging J21 pins without the pinout.

## Missing photos
- J21 from the front and side, on your board (with and without the IMDB).
- The connector of both IMDBs (yours and Vagner's), close up.
- Back of the main board in the J21 area.
