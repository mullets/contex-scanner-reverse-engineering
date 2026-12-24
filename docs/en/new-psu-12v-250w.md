# New HP 815mfp supply: 12 V / 250 W base with four regulated rails

*Translated from [docs/pt-BR/fonte-nova-12v-250w.md](../pt-BR/fonte-nova-12v-250w.md).*

> **Update, Dec 2026:** the base became a PC **ATX supply (12 V only)** and the 24 V comes from a fixed **CPOWER 12→24 V converter** instead of a step-up; the current drawings are the [regulator board v5](../../design/suporte-reguladores/LEIA-ME.md).

**Rafael's decision, 15 Dec 2026:** retire the PPQ-1003D (unreliable start since the beginning; on 15 Dec the 4-winding inductor broke on removal) and build a new supply for the scanner. Material bought on Mercado Livre; assembly planned for **16 Dec**.

Replaces the plan [cheap PSU solution](cheap-psu-solution.md) (ATX + modules): the idea is the same, but the base becomes a 12 V / 250 W supply Rafael already has.

## Architecture (defined by Rafael)

```
12 V / 250 W supply ──┬── step-up 12→~26 V ── 24 V regulator ── voltmeter ──► 24 V  (V4)
                      ├────────────────────────────────── voltmeter ────────► 12 V  (V3)
                      ├── step-down regulator → 5 V ── voltmeter ───────────► 5 V
                      └── step-down regulator → 3.3 V ─ voltmeter ──────────► 3.3 V
Supply ground ──────────── common ground for everything ────────────────────► GND
```

- **24 V:** the 12 V is raised by a step-up converter and then goes through a regulator, to stabilise at 24 V.
- **12 V:** straight from the base supply, already regulated.
- **5 V and 3.3 V:** their own regulators.
- **Each rail has a digital voltmeter**, to see the voltage at all times.

## What the repository already knows that applies to the build

- **Scanner ranges (Contex manual):** 3.3 V ± 0.1 V (minimum 3.20 V). Contex's "5 V" rail is **5.3 V (+0/−0.1 V)**; the ATX was unsuitable precisely because it delivers 5.0 V ([cheap PSU solution](cheap-psu-solution.md)). Set the 5 V regulator to 5.3 V measured at J18, to be confirmed on the board.
- **PPQ connectors (manual FSG/MTM/001 §3.3.2):** CN3 = 3.3 V and GND; CN2 = 5 V, V3 (12 V) and V4 (24 V). Pin numbering in the manual is the reverse of the datasheet's: **go by the silkscreen** ("3.3V", "G", "5V", "V3", "V4"), never by number. **J18** pinout on the scanner side: check with a multimeter before powering.
- **Measure at J18, not at the module output:** the drop in the wires takes 3.3 V out of range. 18 AWG wire or thicker on 5 V, 3.3 V and ground.
- **Rise sequence:** the main hypothesis for the PPQ start problem was 3.3 V rising **after** 5 V (mag-amp). With the ATX (rails rising together) the scanner always started. On the new supply, switch everything with the same switch and watch the start.
- **Pending measurements the build settles:** real current of each rail (to size fuses and regulators) and ripple/noise on 3.3 V, suspected in the S400 FireWire failure.
- **Protection:** a regulator failure can pass the input to the output. Fuse at the input of each rail and over-voltage protection on 3.3 V and 5 V before connecting to the scanner (see the protection section of the earlier plan, not yet validated).

## Sizing (15 Dec, 17:45)

- **Fact (Mean Well datasheet, research/psu/01):** the PPQ-1003D is rated **3.3 V 10 A, 5 V 10 A, 12 V 2 A and 24 V 0.3 A**. The big loads are 3.3 V and 5 V; 24 V is small.
- **Deduction:** a 12 V base is the right choice (the 24 V step-up only needs ~0.7 A in for 0.3 A out). A 24 V base would only make sense if 24 V were the big load, and it is not.
- **Module bought: LM2596 with display** (listing: input 4–40 V, output 1.25–37 V, **2 A continuous**, 3 A with heatsink). **Not verified** whether it is enough for 3.3 V and 5.3 V: the scanner's real current has not been measured yet (the PPQ is 10 A on those rails). Use the LM2596 on those rails only if the measured current stays below ~1.5 A; above that, a higher-current buck module (the earlier plan had 20 A ones) and the LM2596 stays as a display/auxiliary rail. The LM2596 is step-down: it cannot make 24 V from 12 V.

## Test before connecting to the scanner

1. Each rail set on its voltmeter **without the scanner**, with a test load.
2. Rise and shut-down on the oscilloscope (DSO152), without overshoot.
3. J18 pinout checked.
4. Connect to the scanner, measure again **at J18** and adjust.
5. Record voltages, current of each rail and number of good starts in the [test log](../pt-BR/hp815mfp-registro-de-testes.md).

Pending: list of the material bought (models and rated currents of the modules and of the 250 W supply).
