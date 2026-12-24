# How to take FireWire out of the way (study, 5 Dec 2026)

*Translated from [docs/pt-BR/sem-firewire.md](../pt-BR/sem-firewire.md).*

> **Update, Dec 2026:** historical study. FireWire was later made to work by forcing Windows XP to S100 ([how we solved Code 10](firewire-code-10-how-we-solved-it.md)).
>
> **Review 7 Dec:** historical study. The iMac/XP also showed Code 10; swapping VIA for another brand is not a proven solution. The [plan of that time](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) prioritised power/reset and capturing the login on the host.

## Could J5 be another console?

Photo of J5 inspected again on 7 Dec. Its long footprint with dozens of holes favours the hypothesis of an optional SCSI connector, not a three-pin UART. This remains a **DEDUCTION**, without a continuity map. The TI manual documents no console UART of the TSB43AA82; the TEST signals are for manufacturing. A board test connector is still possible. See [analysis and passive procedure](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md#4-o-conector-j5-vazio-seria-um-console-próprio) (Portuguese). Do not connect a serial/JTAG adapter without identifying where the traces go, the level and the pinout. If it is another J connector, it needs separate identification.

Labels: **FACT** (photo, document, page), **DEDUCTION**, **NOT VERIFIED**.

## What the interface board shows

| Statement | Label |
|---|---|
| Our interface board is the **IMDB01** (label "IMDB01"), with the TI TSB43AA82 FireWire chip and a 24.576 MHz crystal. Photo `ef921fba`. | FACT (photo) |
| The IMDB01 has two **empty** positions: **IC3**, a ~100-pin QFP footprint without a chip, and **J5**, a 4-column staggered hole pattern (~50 holes) without a connector. Photo `hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg`. | FACT (photo) |
| Contex's sister board, the **IMDA** (Tx 36/Tx 40/XL 54 families), has **IEEE 1394 + SCSI**. Source: research/equivalentes-erros/09. | FACT |
| The empty IC3 and J5 are probably the SCSI controller and SCSI connector of the IMDA design, not fitted on the HP version. The J5 pattern matches a right-angle 50-pin high-density SCSI connector. | DEDUCTION |
| The firmware has a `show scsi status` command. | FACT (firmware analysis) |
| Contex sold "IEEE 1394 and USB" interface boards (IMGA 6841A001R01, IMHA 6746D001R01), from another generation. No proof that they fit the SUCF01. | FACT (contexparts list) / NOT VERIFIED (compatibility) |

## Three paths, cheapest first

1. **Dedicated station with good FireWire (short term).** The FireWire card that gives Code 10 on the PC is a VIA VT6306, a family with known SBP-2 issues. Test a controller with a **Texas Instruments** chip (PCIe card with TI XIO2213 or similar) or the **white Core 2 Duo iMac**, which has native FireWire, with Windows through Boot Camp. If it works, that machine becomes the scanning station and sends files to the QNAP over the network. Nobody else deals with FireWire. Rafael's report (5 Dec): the Code 10 PC has a VIA chip; the white iMac has a TI chip and the scanner shows up there.
2. **SCSI through the board itself (medium term).** Get an IMDA from a Contex/Vidar Tx with SCSI fitted, or identify the IC3 chip and fit J5. On the PC side, a PCIe SCSI card. Still old technology, but it takes the FireWire chip out of the way. IMDA compatibility with the SUCF01 NOT VERIFIED.
3. **Own USB or network interface board (long term).** Replace the IMDB01 with a new board on the same SUC connector. Requires working out the bus between SUC and IMD (logic analyser) and imitating what the firmware expects from the TSB43AA82. Months of work; only makes sense after the J12 log.

## Ready parts at LPS Computer (USA), checked 5 Dec (decision: do not buy from LPS)
Power supply Q1278-60001/60072 US$ 80.96 (in stock); main board Q1278-60002 US$ 89.10 (in stock); camera board Q1261-60013 US$ 44.96 (in stock); FireWire interface board Q1278-60015 US$ 159.55 (sold out); original 815mfp touch-screen PC Q1278-60008 US$ 491.36 (in stock). https://www.lpscomputer.com/collections/designjet-815mfp-800-copier-5500mfp-4200-scanner-parts
