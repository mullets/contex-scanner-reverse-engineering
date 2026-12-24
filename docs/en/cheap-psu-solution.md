# Low-cost power solution for the HP 815mfp (Contex GB67M)

> **Update, 24 Dec 2026 — read first.** This document is from the fault-finding stage (5–7 Dec). Since then: **Code 10** was solved (the scanner does not answer at S400; XP forced to S100: [how we solved it](firewire-code-10-how-we-solved-it.md)); the **camera without signal** was the lamp harness unplugged (15 Dec); **start-up** works on an ATX supply (the PPQ-1003D is gone); and the scanner **scans through JETimage** since 18 Dec. Current situation: [status, Dec 2026](hp815mfp-status-2026-12.md).

> **7 Dec review: not validated for connection to the scanner.** Protection, continuous current, thermal behavior, sequencing and transient response require dummy-load tests. The earlier price excludes a validated overvoltage protection circuit.

Portuguese (main): [solucao-barata-fonte.md](../pt-BR/solucao-barata-fonte.md)

Status: **plan, not built or tested yet** (5 Dec 2026).
Goal: correct, adjustable 3.3 V and 5.3 V at J18 without relying on the original PPQ-1003D. Uses parts we already own.

## Why this route

- Fact: the PPQ-1003D does not start reliably (J18 has to be re-plugged). A PC ATX supply starts first time.
- Fact: an ATX supply does not deliver 5.3 V. Its 5 V sits below the scanner's window (5.3 V, +0/−0.1 V).
- Fact: the ATX 3.3 V is not adjustable. Wiring drop pushes it out of the window (±0.1 V).
- Decision: take only 12 V from the ATX and make 5.3 V and 3.3 V with adjustable buck modules, set at J18 itself.

## Block diagram

```
ATX (HP) 12 V ──┬── fuse F1 ── buck module A ── TVS D1 ──► 5.3 V  (J18)
                ├── fuse F2 ── buck module B ── TVS D2 ──► 3.3 V  (J18)
                ├── fuse F3 ──────────────────── TVS D3 ──► 12 V   (J18)
                └── fuse F4 ── 12→24 V converter ─ TVS D4 ► 24 V   (J18)
ATX ground (black) ────────── common ground ──────────────► GND (J18)
ATX PS_ON (green) ── switch ── ground   (turns the ATX on and off)
```

Optional: if 12 V measured at J18 is below 12.0 V, use a third buck module fed from 24 V and set to 12.5 V instead of the direct link.

## Parts

| Item | Qty | Cost | Note |
|---|---|---|---|
| HP ATX supply | 1 | R$ 0 | already owned |
| 12→24 V converter CY12S24V5A4L (5 A) | 1 | R$ 0 | already owned |
| "300 W 20 A adjustable DC-DC buck" module | 2 | R$ 99.80 | continuous capacity, temperature and transient performance unmeasured |
| Inline mini blade fuse holder with fuses | 4 | ~R$ 12 | values below |
| TVS diodes | 4 | ~R$ 8 | parts below |
| Wire and pin adapters | — | R$ 0 | from the current rig |
| **Total** | | **~R$ 120** | |

Left out: ATX extension cable, new housings and crimp tool. We keep the pin adapters already fitted to the original connectors.

## Protection

Main risk: converter failure passing input voltage to the load. The proposed TVS/fuse combination does not guarantee logic protection or timely fuse opening. Standoff is not clamp voltage; see the [corrected Portuguese protection section](../pt-BR/solucao-barata-fonte.md#proteção) for the manufacturer data. The table below is historical and unapproved. Design and test coordinated overvoltage protection before using the scanner as a load.

| Rail | Fuse (input) | TVS (output, rail to ground) | Note |
|---|---|---|---|
| 5.3 V | 5 A | SMCJ6.0A (6.0 V stand-off) | stand-off above 5.3 V so it does not conduct in normal use |
| 3.3 V | 3 A | unidirectional TVS, 3.3–3.6 V stand-off | **not selected**: check actual curves, current, tolerance and clamping; do not infer protection from standoff |
| 12 V | 5 A | SMCJ13A (13 V stand-off) | |
| 24 V | 5 A at the converter input | SMCJ26A (26 V stand-off) | |

Fuse values are **provisional**. Resize after measuring real current per rail (gate 0 of the bench plan): about 1.5 to 2 times the measured input current.

## Assembly and adjustment

**Scanner connection deferred:** first complete protection, pinout checks and load tests including start/shutdown. The steps below preserve the original proposal, not a validated build.

1. **Set each module with no load before connecting the scanner.** New modules often ship at a random output. Bring module A to 5.30 V and module B to 3.30 V, measured at the output.
2. **Check the ATX 12 V with no load on 5 V.** Older ATX supplies regulate 12 V together with 5 V. If 12 V goes above 12.6 V or below 11.4 V, put a 10 Ω / 5 W resistor on the ATX 5 V (about 0.5 A).
3. **Ground first.** All negatives (ATX, modules, 24 V converter) go to one ground point that runs to J18. Use 18 AWG or heavier on 5.3 V and ground; double thinner wire.
4. **Connect the rails to J18 through the pin adapters.** The J18 pinout is **UNVERIFIED**: check every pin with a meter (or against the adapter photos) before powering up.
5. **Fine-tune at J18 with the board running.** Turn each trimmer until J18 reads 5.30 V and 3.30 V, which removes the wiring drop. Target for 5.3 V: 5.25 to 5.30 V (the upper limit is hard). Target for 3.3 V: 3.25 to 3.35 V.
6. **Start test:** 30 consecutive cold starts (gate 2 of the bench plan), logging how many boot and whether FireWire enumerates.

## Known risks

- Continuous capacity and thermal performance are unknown; verify with a dummy load rather than relying on the advertised 20 A.
- Ripple on cheap modules is higher than on a good supply. Measure with a scope at J18 and compare with the PPQ-1003D.
- Rail rise order differs from the original supply. If the board does not reset cleanly, that is the first suspect.
- LME vs LMF board type is still unknown. On LMF, the main board's 3.3 V comes from the LMF.

## Ready-made supplies evaluated (5 Dec 2026)

Searched Brazilian stores (Magalu, KaBuM!, Mercado Livre). No ready-made supply came out cheaper than the modules.

| Rail | Ready-made supply | Price | Compared with |
|---|---|---|---|
| 5.3 V | Generic 5 V 10 A enclosed supply with trimmer (typical ±10%, reaches 5.5 V) | R$ 84.55 | module: R$ 49.90 |
| 5.3 V | Mean Well LRS-50-5 | R$ 150.14 | module: R$ 49.90 |
| 3.3 V | No cheap 3.3 V supply found in Brazil (LRS-50-3.3 is about US$ 14 abroad, no local offer found) | — | module: R$ 49.90 |
| 12 V | Generic 12 V 10 A | R$ 36 to 49 | ATX: R$ 0 |
| 24 V | Generic 24 V 5 A | R$ 60.43 | converter: R$ 0 |
| 5/12/24 V | Mean Well RT-65 (triple output; RT-65C is R$ 252.36 on Mercado Livre) | ~R$ 250 | no 3.3 V; 5 V only 4 A |

Cheap lead to check: used Cisco "Fontek" 5 V 10 A supply, R$ 29.08. Unknown whether its 5 V trims up to 5.3 V.

## Fallbacks if this fails

- Mean Well LRS-75-24 (R$ 195.28) replacing the ATX and the converter, feeding the modules. Only if total draw stays below 75 W.
- Mean Well HRPG-150-5 and HRPG-150-3.3 with remote sense: exact voltage at J18, much higher cost.
- The custom psu-v2 board (paused) is in [design/psu-v2](../../design/psu-v2/README.md).
