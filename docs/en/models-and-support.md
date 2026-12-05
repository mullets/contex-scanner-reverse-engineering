# Models, years and support situation

## The HP Designjet 815mfp scanner is a Contex scanner

- **FACT** (firmware): firmware `6G_1094` identifies the hardware as scanner ID `1B`, board `SUCF`. It belongs to the Contex **Cougar / Chameleon** family with two cameras. The interface board it uses is the `IMDB01` (FireWire only).
- **FACT** (HP support pages): HP groups the "Designjet cc800ps, 815mfp and Scanner 4200" in the same knowledge-base articles, so the 815mfp and the standalone Scanner 4200 are the same scanner engine.
- **FACT** (Contex 2004 technical overview, found on manualzilla): the line-up at that time listed Cougar Tx 36", Chameleon Tx 36" and Hawk-Eye Cx 36", all with FireWire + Ultra-fast SCSI.

## Similar and related models

| Model | Relationship | Confidence |
|---|---|---|
| HP Designjet Scanner 4200 | Same scanner without the printer in the same housing | FACT (shared HP support articles) |
| Contex Cougar Tx 36 (Base / Plus) | Same family | FACT (2004 overview; firmware model table) |
| Contex Chameleon Tx 36 (Base / Plus) | Same family, 400 dpi optical | FACT (2004 overview) |
| Contex Hawk-Eye Cx 36 | Sibling; the owner has a Hawk-Eye G36 whose board family (HC68A) differs from the 67D | **DEDUCTION**: no parts compatibility has been shown. Use only as a measurement reference |
| Contex HD Ultra (RA67G) | Much newer generation (Gigabit Ethernet + USB2) | Different design; listed here because the owner has one |

The firmware package 1094 also contains FPGA images for other scanner variants (`SUCA00_0007`, `SUCA00_0026`, `SUCA09_0018`, `SUCA0A_0007`, `SUCA_05_0014`, `SUEA0C_0003`, `SUEA0C_0005`). Which board revision uses which image is a **DEDUCTION** from the file names.

## Years

| Item | Value | Source |
|---|---|---|
| Contex Cougar/Chameleon/Hawk-Eye line-up published | 2004 | Contex technical overview (manualzilla) |
| Firmware files inside package 1094 (`6G_1094.fir`, FPGA images) | file dates Sep 2005 | archive timestamps (FACT, but a build date is not a release date) |
| Scanner Maintenance 2.1 (build 3185) | Oct 2005 | installer timestamp |
| Firmware installer `fw60060-1094.exe` | 7 Jun 2018 | installer timestamp (a repackaging date) |
| End-of-life date of the 815mfp | 21 Jun 2006 | Icecat product catalogue; **third-party, indicative only** |
| **Year of manufacture of the owner's unit** | **not recorded** | Read it from the rating/serial label of the scanner and enter it in [models/hp-designjet-815mfp/README.md](../../models/hp-designjet-815mfp/README.md). The PSU photo we have does not show a legible date code |

## Support situation

- **REPORTED** (owner): the manufacturer declines to support the scanner and offers no repair path, schematics or replacement boards. This is the owner's experience and has not been independently verified here.
- **FACT**: HP's public support page for the 815mfp still exists and lists legacy knowledge-base articles (preventative maintenance kit, touch-screen alignment, "Scanner not found"), but they are user-level troubleshooting, not board-level repair.
- **FACT**: Contex states on its service page that it commits to supply spare parts for a minimum of 5 years after announcing termination of a product, and publishes a "Scanner Spares Termination List". The Cougar/Chameleon family is far outside that window.
- **FACT**: HP has announced discontinuation of supplies for the DesignJet 100/500/800 plotter series (a different product, the printer half of the 815mfp bundle).
- **FACT**: a thread on the HP Support Community describes the same symptom ("device recognized but not working", Windows 2000, HP software 3.0.1 plus WIDEsystem) from a São Paulo heritage-digitizing nonprofit. We believe it is this owner's thread (**DEDUCTION**); we have not checked whether it was ever resolved.

Because of this, the plan is to reverse engineer the whole scanner and, later, the other Contex models the owner has, and to publish the results.
