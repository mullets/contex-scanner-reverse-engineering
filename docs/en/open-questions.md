# Open questions (815mfp)

*Translated from [docs/pt-BR/perguntas-em-aberto.md](../pt-BR/perguntas-em-aberto.md).*

> **Update, 24 Dec 2026 — read first.** This document is from 6–7 Dec, the fault-finding stage. Since then: **Code 10** was solved (the scanner does not answer at S400; XP forced to S100: [how we solved it](firewire-code-10-how-we-solved-it.md)); the **camera without signal** was the lamp harness unplugged (15 Dec, 19:02); **start-up** works on an ATX supply (the PPQ-1003D is gone); **100-50195** cleared with Erase Parameter Blocks; and the scanner **scans through JETimage** since 18 Dec. Current situation: [status, Dec 2026](hp815mfp-status-2026-12.md). The text below is kept as history; do not repeat tests from it without checking the [test log](../pt-BR/hp815mfp-registro-de-testes.md).

Updated on 7 Dec 2026. Source at the time: [bench summary](../pt-BR/hp815mfp-resumo-2026-12-07.md). Next plan then: [power and FireWire](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md).

## Active questions (as of 7 Dec)

1. What mechanism causes the hard start: PPQ, contact/return, ramp, reset or another rail? Not enough oscillograms.
2. Does a supply checked under load fix the FireWire login in an A–B–A comparison? Earlier ATX tests had rails out of range.
3. Is the interface fault reversible, earlier damage or an independent cause? What is the exact marking/revision of the TSB43AA82 on each board?
4. How does the IMDB power the local 1.8 V core and the PLL? What state are /EN, XRESETL and XRESETP in? Where does the main CPU's reset come from?
5. Does the host transmit the login write, to which address, and what answer does it get? The scanner snapshots do not prove there was no attempt.
6. Is the claimed CRC reproducible with the full ROM read by the host? What is the real effect on the systems? How does the installed firmware relate to the analysed binary?
7. What causes camera A's stitching failure? Position is a hypothesis; white reference and calibration also need checking.
8. Real current per rail, drop across contacts and behaviour at start-up/shut-down.
9. Cleaning and recovery of the borrowed IMDB's oxidised connector; result in a controlled comparison.
10. Final physical map of connectors/cameras, the element between 5V_CAM and +5, the correct white plate and the manufacturing identification of each unit.
11. Compatibility with Hawk-Eye G36 (HC68A) parts: not demonstrated.

## Questions already answered or superseded (as of 7 Dec)

- J12 is the console: RS-232 link working at 111607 baud, with public logs from 7 Dec.
- Observed firmware: Executable 1335; FPGA 0021 on our own SUCF00 and 0026 on the borrowed SUCF01. Do not confuse version identification with full binary identity.
- Cameras identified as CBIA; our own board loads both. The 40-76 on the borrowed board does not show that both cameras are dead.
- Intel 386EX RESET: pin 110 according to report 82; physical tracing and the generator remain pending.
- Use the console's current text error; the old LED-counting question does not replace diagnosis by log.
