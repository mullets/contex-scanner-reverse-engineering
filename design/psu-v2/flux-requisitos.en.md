# Requirements: Contex GB67M PSU v2 (replacement for Mean Well PPQ-1003D)

## Context
- Scanner: Contex GB67M (HP Designjet 815mfp). Original PSU Mean Well PPQ-1003D (EOL 2017). Loads: main board SUCF01 (386EX CPU, Altera FPGAs, SRAM), camera boards, FireWire interface board (TI TSB43AA82, needs VCC >= 3.0 V), lamp/motor board.
- Architecture (decided): certified Mean Well HRP-150-24 (24 V, 6.3 A, PFC) handles mains. THIS BOARD IS LOW VOLTAGE ONLY: 24 V bus in, four outputs.
- Lessons adopted: size copper for current (2 oz outer layers); no linear regulator on any loaded rail; signal-rated switch for enable; one LED per rail; protected monitor dividers; test point + GND next to it for every rail.

## Outputs
| Rail | Set point | Window | Continuous | Notes |
|---|---|---|---|---|
| +3.3 V | 3.30 V | 3.20-3.40 V; trim limited 3.15-3.39 V | 10 A | Feeds FPGAs (abs max 4.6 V) and FireWire board. Current limit 12 A via eFuse or shunt. |
| +5.3 V | 5.25 V measured at the load (remote sense via J7) | never above 5.30 V at J18; trim limited 5.10-5.35 V | 10 A | Original PPQ needed min load 2 A on this rail; new design must need none. |
| +12 V | 12.40 V | 12.20-12.60 V | 2 A | Motors/CCD/fan. |
| +24 V | bus pass-through | 23-25 V | 0.3 A cont., motor peaks | Through eFuse (TI TPS26600 preferred). No 12->24 V converter. |

Preferred converters: one family for 3.3 V and 5.3 V, controller LTC3833 with external MOSFETs; 12 V LM76003. Substitute only if not available (LCSC / Digi-Key / Mouser). Pre-bias safe start-up (must not sink current from a pre-charged output).

## Sequencing
- 3.3 V, 5.3 V, 12 V start together from a common enable; during ramp 5.3 V and 12 V never below (3.3 V - 0.2 V); all in window within 20 ms of each other.
- 24 V output enabled only after 3.3 V and 5.3 V are in window (power-good).
- Start-up time from bus valid: <= 3 s total is acceptable.
- Sequencer suggestion: ADM1186-1 or equivalent supervisor logic.

## Protection
- Per-rail OVP: own comparator, 0.1 % divider.
  - 3.3 V: slow stage 3.51-3.58 V, SCR crowbar ~3.60 V.
  - 5.3 V: trip 5.60-5.70 V, crowbar.
  - 12 V and 24 V: OVP with latch.
- Latch off on first overcurrent; latched fault cleared by bus power cycle or a local RESTART push button; minimum off time 1.03 s.
- Active output discharge (~11 ms) when off.
- Undervoltage lockout on the 24 V bus.
- Reset output to the scanner: footprint only, DNP by default (scanner CPU RESET is active HIGH; never connect to it).

## Connectors (Molex Mini-Fit Jr. 4.2 mm, common ATX family, vertical through-hole)
| Ref | Function | Type | Pins |
|---|---|---|---|
| J1 | 24 V bus input from Mean Well | 2x2 | 2x +24 V, 2x GND |
| J2 | Main board SUC (scanner J18) | 2x4 | +3.3 V, +5.3 V, +12 V, GND; final pinout TBD after harness measurement, keep assignment easy to change |
| J3 | Lamp/motor board (LMx J10) | 2x3 | +5.3 V, +12 V, +24 V, GND |
| J4 | FireWire interface board | 2x2 | +3.3 V, +5.3 V, 2x GND |
| J5 | Spare | 2x2 | +12 V, +5.3 V, 2x GND |
| J6 | Monitor | 1x6 2.54 mm header | 3.3 V/2.0, 5.3 V/3.2, 12 V/8.0, 24 V/16.0 (0.1 % dividers, max 2.0 V at pin, series-protected), 2x GND |
| J7 | 5.3 V remote sense | 1x2 2.54 mm header | sense+, sense- |

## Grounding and mechanics
- Do NOT bond output GND to chassis; leave a DNP 0 ohm / RC footprint to the mounting hole M1.
- Board outline 177.8 x 107.95 mm; 4 mounting holes 3.96 mm on a 165.1 x 95.25 mm pattern (same as PPQ-1003D).
- Convection cooled, 50 C ambient.
- 4-layer, 2 oz outer copper (layout is a later step, not now).

## Pending (do not block the schematic)
- Exact pinout of J2/J3/J4 (harness measurement).
- Lamp board type LME/LMF (3.3 V path).
