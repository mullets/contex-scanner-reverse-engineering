# Models, years and support status

*Translated from [docs/pt-BR/modelos-e-suporte.md](../pt-BR/modelos-e-suporte.md) (re-translated 24 Dec 2026).*

## The HP Designjet 815mfp scanner is a Contex scanner

- **FACT** (firmware): firmware `6G_1094` identifies the hardware as scanner ID `1B`, board `SUCF`. It belongs to the two-camera Contex **Cougar / Chameleon** family. The interface board is the `IMDB01` (FireWire only).
- **FACT** (HP support): HP groups "Designjet cc800ps, 815mfp and Scanner 4200" in the same articles, so the 815mfp and the stand-alone Scanner 4200 share the same scanner engine.
- **FACT** (Contex Technical Overview 2004, on manualzilla): the line-up of the time listed Cougar Tx 36", Chameleon Tx 36" and Hawk-Eye Cx 36", all with FireWire + Ultra-fast SCSI.

## Similar models

| Model | Relation | Confidence |
|---|---|---|
| HP Designjet Scanner 4200 | Same scanner, without the printer in the same cabinet | FACT (shared HP articles) |
| Contex Cougar Tx 36 (Base / Plus) | Same family | FACT (2004 overview; firmware model table) |
| Contex Chameleon Tx 36 (Base / Plus) | Same family, 400 dpi optical | FACT (2004 overview) |
| Contex Hawk-Eye Cx 36 | Relative; the owner has a Hawk-Eye G36 whose board family (HC68A) differs from 67D | **DEDUCTION**: parts compatibility not demonstrated. Use only as a measurement reference |
| Contex HD Ultra (RA67G) | Much newer generation (Gigabit Ethernet + USB2) | Different design; listed because the owner has one |

Package 1094 also contains FPGA images for other variants (`SUCA00_0007`, `SUCA00_0026`, `SUCA09_0018`, `SUCA0A_0007`, `SUCA_05_0014`, `SUEA0C_0003`, `SUEA0C_0005`). Which board revision uses which image is a **DEDUCTION** from the names.

## Years

| Item | Value | Source |
|---|---|---|
| Cougar/Chameleon/Hawk-Eye line published | 2004 | Contex Technical Overview |
| Files inside package 1094 (`6G_1094.fir`, FPGAs) | file dates Sep 2005 | package timestamps (FACT; build date is not release date) |
| Scanner Maintenance 2.1 (build 3185) | Oct 2005 | installer timestamp |
| Installer `fw60060-1094.exe` | 7 Jun 2018 | timestamp (repackaging date) |
| End of life of the 815mfp | 21 Jun 2006 | Icecat catalogue; **third-party source, indicative only** |
| **Manufacturing year of the owner's unit** | **not recorded** | Read it on the scanner's serial/rating label and fill in [models/hp-designjet-815mfp/README.md](../../models/hp-designjet-815mfp/README.md). The supply photo we have shows no legible date code |

## Support status

- **REPORTED** (owner): the manufacturer refuses support and offers no repair path, schematics or replacement boards. This is the owner's experience, not independently verified here.
- **FACT**: HP's public support page for the 815mfp still exists and lists old articles (preventive maintenance kit, touch-screen alignment, "Scanner not found"), but they are user-level, not board repair.
- **FACT**: Contex says on its service page that it commits to supplying parts for at least 5 years after announcing a product's end, and publishes a "Scanner Spares Termination List". The Cougar/Chameleon family is far outside that window.
- **FACT**: HP announced discontinuation of supplies for the DesignJet 100/500/800 plotter series (another product, the printer half of the 815mfp set).
- **FACT**: a thread in the HP Support Community describes the same symptom ("device recognised but does not work", Windows 2000, HP software 3.0.1 and WIDEsystem), from an archive institution in São Paulo. We believe it is this owner's thread (**DEDUCTION**); we did not check whether it was resolved.

That is why the plan was to reverse engineer the whole scanner and then the owner's other Contex models, and publish the results. *(Dec 2026: the 815mfp now works — see [status](hp815mfp-status-2026-12.md).)*
