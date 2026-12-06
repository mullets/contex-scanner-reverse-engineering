# Flux executor report "Native PSU Schematic Capture" (copied 5 Dec 2026)

**Result: nothing was captured in the project.** 0 components, 0 nets. Research and planning only; execution stopped because the account ran out of ACUs.

## Stock checked
- LTC3833EFE#PBF: Digi-Key 643, Mouser 72, LCSC 0.
- LM76003RNPR: LCSC 1821.
- TPS26600PWPR: LCSC 4537.
- ADM1186-1: in library, no stock data → replaced by discrete window comparators and logic.

## Datasheet facts (as cited by the agent; re-verify before use)
- **LTC3833:** 0.6 V reference (±0.67 % over temperature); RUN threshold 1.2 V; soft-start 1 µA on TRACK/SS; RT(kΩ) = 41550/f(kHz) − 2.2; current limit set by VRNG (30 mV to GND, 50 mV to INTVCC), valley limit, so output limit = VSENSE/RSENSE + ΔIL/2.
- **LTC3833 remote sense:** no DIFFOUT pin; VOSNS+ (divider tap) and VOSNS− (negative output terminal), ±500 mV remote-ground range. MODE grounded = pulse-skipping, blocks negative current (pre-bias safe). Bootstrap needs external Schottky. EXTVCC switchover 4.6 V.
- **TPS26600:** current limit = 12/RILIM(kΩ); 402 kΩ on MODE = latch-off; UVLO threshold 1.19 V; FLT also asserts during startup (must be blanked).
- **TPS3700:** OUTA on undervoltage (INA+), OUTB on overvoltage (INB−); 400/394.5 mV, ±1 %, open-drain.
- **LTC4365:** 0.5 V UV/OV references.
- **LM76003:** EN 1.204 V; internal 6.3 ms soft-start; pre-bias safe.

## Planned architecture (not captured)
- **Input and disconnect:** fuse → SM6T33A TVS → LTC4365 with back-to-back BSC010N04LS6 FETs. UV 20.1 V, OV 28.1 V (3.92 MΩ / 28.7 kΩ / 71.5 kΩ). Shutdown driven by the latch, so the disconnect works even if a buck high-side FET fails shorted.
- **Always-on supply:** TPS7B91050, 5 V aux from the fused input, ahead of the disconnect.
- **Latch:** 74LVC1G74 + SN74LVC2G17. TPS3808 with 330 nF: 1.89 s nominal holdoff after power-up or RESTART (~1.3 s worst case, ≥ 1.03 s). Second TPS3808 (22 nF, ~126 ms) blanks UV and FLT during startup.
- **3.3 V:** LTC3833, 400 kHz, 2.2 µH (SRP1265A-2R2M), 3 mΩ sense, 10.0 k/45.3 k → 3.318 V.
- **5.3 V:** LTC3833, 3.3 µH, remote divider 12.0 k/93.1 k → 5.255 V at load. Fallback resistors S+/S− to local output/GND for open sense wire. Local ceiling loop (OPA333 + LM4040A20, 15.6 k/10.0 k, 5.243 V nominal) injects into VOSNS+ to override remote sense.
- **12 V:** LM76003, 107 k/9.42 k → ~12.43 V.
- **24 V pass-through:** TPS26600, latch-off.
- **Ramps:** ratiometric tracking 12 V → 5.3 V → 3.3 V.
- **OVP:** TLV3201 comparators, LM4040A20 references (0.1 %): 3.3 V slow 3.547 V; 3.3 V SCR crowbar 3.602 V; 5.3 V SCR crowbar 5.652 V (MCR12DSNT4G); 12 V OVP 13.3 V and 24 V OVP 26.0 V, latch-off only.
- **PG windows (TPS3700):** 24 V eFuse enabled only when 3.3 V and 5.3 V windows are good.
- **J6 monitor:** /2, /3.2, /7.97, /16, each with 1 k series and TLV431B clamp ~1.92 V.
- **Discharge:** latch inverted output drives AO3400A with 4.7 / 4.7 / 33 / 100 Ω, ~11 ms to 10 % (estimated capacitance).
- **Connectors:** J1 1724470204, J2 1724470208, J3 39281063, J4/J5 2×2. RESET and chassis options DNP.

## Tolerance concern
Worst-case reference drift at 50 °C: 3.3 V slow-OVP max (~3.572 V) and SCR min (~3.573 V) touch; trip order not guaranteed.

## Remaining work
1. Capture every block. 2. Role/notes per part. 3. ERC. 4. Calculations document. 5. Fix monitor divisors in spec. 6. Bench-validate ceiling loop stability, LTC3833 compensation, motor peaks, harness drops, HRP adjustment. 7. Recheck stock: SRP1265A-2R2M (11 at LCSC), LM4040A20 (24 at LCSC).

## Open decisions (agent defaults)
1. 24 V UV: report only. 2. 12 V/24 V windows: status only (13.3 V / 26.0 V OVP latch). 3. TPS26600 limit ~2.0 A latch-off (max ~2.23 A). 4. Input fuse 10 A fast (Littelfuse 0154010.DR), maybe time-delay after inrush measurement.
