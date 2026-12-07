# HP Designjet 815mfp: test log

> **7 Dec update:** the translated entries below are historical and incomplete. Full later session results and logs are in the [Portuguese test log](../pt-BR/hp815mfp-registro-de-testes.md) and [session summary](../pt-BR/hp815mfp-resumo-2026-12-07.md). Use the [current bench plan](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). No new hardware results were added by the documentation review.

Append new sessions at the bottom. Record the date, what you did, what you measured and what you only guessed.

## Session 1: 4 Dec 2026 (owner at the bench, analysis in parallel)

| # | Test | Result | Label |
|---|---|---|---|
| 1 | Rails on the main board, original PSU, good start | 12V_CAM 12.19, 5V_CAM 5.27, +3 3.23, +5 5.03, APEX_SUP 1.79 V; panel dark vs lit almost identical | MEASURED |
| 2 | Rails with original PSU on a failed start | +5 = 4.95 V | MEASURED |
| 3 | Rails with a PC ATX supply | Starts first time. 5V_CAM 4.98, +5 4.65, +3 3.16 V (below the manual) | MEASURED |
| 4 | PSU trim-pot test | n=1, not conclusive | MEASURED |
| 5 | J18 reseated several times | Panel starts only after repeated replugging with the PPQ | REPORTED |
| 6 | Panel LED pattern | Diagnostic red + 2 blinks; Ready vs Wait not recorded | REPORTED / UNVERIFIED |
| 7 | Interface board removed | Panel shows Ready 4x (class IMB/IMD); back to 2x after reseating | MEASURED |
| 8 | Disconnect each camera | Blink code does not change | MEASURED (consistent with firmware, see findings) |
| 9 | Scan-dump from test software | Error 30 (correction, camera B) = 30-141, plus "Lower original guide plate" warning; guide is down but its sensor does not read; then a run-time error | REPORTED |
| 10 | FireWire on 3 PCs, 2 IM boards, 2 ports, 2 cables | Windows names the device; Code 10; also in boot mode; D4 on the interface blinks | MEASURED |
| 11 | J12 voltages | 0 V, 0 V, −5.6 V (scanner on) | MEASURED |
| 12 | Photos of PSU, main board, IM boards | Used for component list and annotated maps | FACT |
| 14 | Scan-dump with the scanner off | Gives the same 30-141 and guide-plate warning: **row 9 is a program artefact, not a real error** (reported 5 Dec) | REPORTED |
| 16 | Main board and PSU | Two main boards tried; the original PSU already went to a repair technician (partial recap) and nothing changed. Own oscilloscope (basic Chinese model) arrives the week of 7 Dec | REPORTED |
| 17 | Host FireWire chipset | PC with Code 10: **VIA** controller. White iMac Core 2 Duo: native **Texas Instruments** FireWire, where the scanner shows up (row 15). Not yet tested: Windows on the iMac (Boot Camp) and the SBP-2 `ioreg` check | REPORTED |
| 15 | White iMac Core 2 Duo, native FireWire (not VIA) | System Report → FireWire lists the scanner: Config ROM is read on a non-VIA controller too. SBP-2 login not yet checked (`ioreg` pending) | REPORTED |
| 13 | Camera error and Code 10 with each supply | Both errors occur **with the original PSU and with the ATX** (reported 5 Dec) | REPORTED |

Interpretation so far:

- The original PSU is involved in the hard start (the ATX starts it). Mechanism unknown. A simple 5 V threshold is unlikely.
- 30-141 points at a light-profile problem (glass, lamp, calibration) rather than a dead camera, but the LED class must be confirmed.
- The FireWire fault is common to every PC and IM board tried, so it is either on the scanner side (main board, J21, state of the firmware) or in the Windows SBP-2 stack. The Mac/Linux test separates the two.
- (5 Dec) Both errors occur with two different supplies, one within and one outside the limits, so the supply (level or ripple) is an unlikely cause of them. The hard start remains a separate PPQ problem.

## Session 2: planned for Mon 7 Dec 2026

See [hp815mfp-bench-checklist.md](hp815mfp-bench-checklist.md). Results to be added here.

## Tools built for the tests

| Tool | Purpose |
|---|---|
| [`tools/esp32-monitor`](../../tools/esp32-monitor/scanner_monitor.ino) | Records the rise of the 3.3 V and 5 V rails at power-on, watches for dips, and relays a serial tap. Voltage dividers only; never connect the ESP32 3V3/5V pins to the scanner |
| [`tools/maps`](../../tools/maps/) | Draws annotated pin maps on board photos |
