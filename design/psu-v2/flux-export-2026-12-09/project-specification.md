<!-- Copiado do Flux (project-specification~aq, atualizado 2026-12-06T00:44:44Z) em 2026-12-09 -->
# Project Specification

**Status: Draft — schematic only.** Replace the Mean Well PPQ-1003D in the Contex GB67M / HP Designjet 815mfp scanner. The external Mean Well HRP-150-24 handles mains; no mains circuitry on this board. Convection, 50 °C ambient. No firmware planned.

## Power and control

- 24 V / 6.3 A source → 24 V bus UVLO → three parallel bucks plus separately enabled protected 24 V pass-through.
- 3.30 V / 10 A: 3.20–3.40 V normal, trim stops 3.15–3.39 V; 12 A current cutoff nominal. Slow OVP 3.51–3.58 V, SCR OVP about 3.60 V.
- 5.25 V at load / 10 A: two-wire remote sense with local fallback and a local 5.30 V ceiling; trim request 5.10–5.35 V is subordinate to ceiling. Crowbar/latch at 5.60–5.70 V. Zero minimum external load.
- 12.40 V / 2 A: 12.20–12.60 V window, OVP and latch. 24 V / 0.3 A steady plus unmeasured motor peaks: 23–25 V, eFuse, OVP and latch. Prefer LTC3833 ×2, LM76003, TPS26600, ADM1186-1 or equivalent where needed. Verify distributor stock at LCSC, Digi-Key or Mouser.
- Common enable for buck rails, pre-bias safe, 5.3 V and 12 V never below 3.3 V minus 0.2 V during ramp; windows within 20 ms, startup ≤3 s, 24 V after both low rails in window. Latch first OC, clear by power cycle or RESTART; minimum off 1.03 s; active discharge ~11 ms. Independent OVP comparators with 0.1% dividers. One LED per output and one test point pair per output.

## Power budget (draft)

At rated buck outputs: 33 W + 52.5 W + 24.8 W = 110.3 W. Assuming 90% combined converter efficiency at 23 V, buck input ≈5.33 A; plus 0.3 A steady pass-through ≈5.63 A before auxiliaries. At 85% ≈5.94 A total, leaving ≈0.36 A before auxiliaries versus 6.3 A nameplate. Do not assume simultaneous maximum motor surge and full buck loads until motor inrush, PSU temperature derating, undervoltage envelope and dynamic headroom are tested. Actual light and typical load unknown.

## Interfaces

- J1 Mini-Fit Jr. vertical 2×2: two 24 V and two GND. J2 2×4: scanner J18 main board, 3.3 V, 5.3 V, 12 V, GND. J3 2×3: lamp/motor, 5.3 V, 12 V, 24 V, GND. J4 2×2: FireWire 3.3 V, 5.3 V, two GND. J5 2×2: spare 12 V, 5.3 V, two GND. J2/J3/J4 cavity maps provisional, do not connect harness until verified; verify J5 mating if used. Lamp variant LME/LMF pending.
- J6 1×6 2.54 mm: four series-protected 0.1% divider outputs, two GND. Keep nominal /2.0, /3.2, /8.0, /16.0 ratios: all are below 2.0 V in normal operation. Add independently verified fault clamps and series resistors. J7 1×2 2.54 mm: load S+ and S−. 5.25 V at the load and ≤5.30 V at J18 permit at most 50 mV (5 mΩ loop at 10 A) even before errors and transients; verify the harness and prioritize connector ceiling.
- Scanner RESET active high: DNP isolated footprint only, never connect. No GND/chassis bond: M1 chassis node with DNP 0 Ω / RC option only.

## Physical and manufacturing (later)

177.8 × 107.95 mm outline; four 3.96 mm holes on 165.1 × 95.25 mm pattern; four layers, 2 oz outer copper. No PCB outline, placement, routing, or fabrication changes in this pass. Verify mating pin numbering and contact ampacity at 50 °C before release.
