# Open questions (815mfp)

Updated 7 Dec 2026. The [Portuguese list](../pt-BR/perguntas-em-aberto.md) and [current power/FireWire plan](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) are authoritative.

1. What causes the hard start: PSU, contacts/return, ramp, reset or another rail?
2. Does a verified in-spec supply restore SBP-2 login in an original/reference/original comparison? Previous ATX tests were outside the scanner's rail limits.
3. Reversible failure, prior permanent damage or an independent fault? Confirm each interface chip marking/revision, local core supply and reset circuit.
4. What does the host actually transmit and receive during login? A missing scanner-side trace is insufficient.
5. Can the claimed CRC mismatch be reproduced from a complete host-side ROM dump, and does it matter to the host? Establish the relation between installed and analyzed firmware.
6. What causes camera A stitching failure? Check alignment, white reference and calibration.
7. Actual rail currents, contact drops, oxidized connector recovery and cold-start/shutdown behavior.
8. Camera connector mapping, the element between 5V_CAM and +5, correct white plate and unit manufacturing identification.
9. Compatibility with Hawk-Eye G36 parts remains unproven.

Resolved: J12 works as RS-232 at 111607 baud; logs identify Executable 1335, original SUCF00/FPGA0021 and borrowed SUCF01/FPGA0026. Both CBIA cameras load with the original main board. Intel 386EX RESET pin 110 is documented in report 82; its physical driver still needs mapping.
