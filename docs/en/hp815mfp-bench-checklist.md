# HP 815mfp — current bench checklist

Updated 7 Dec 2026. The detailed, current procedure is the [power/reset/FireWire plan](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md), with an English summary. No new hardware tests were performed in this documentation update.

1. Preserve backups, original panel, switches and board/firmware identity; boot itself can reset PMB data.
2. Inspect unpowered connectors/returns and map accessible local power/reset points.
3. Measure PSU output, J18 and interface-side rails. The DSO152 is one-channel/200 kHz: useful for slow ramps, insufficient to exclude fast noise or validate the clock.
4. Compare original/reference/original supply with the same configuration. Verify the reference under load; the proposed buck supply protection is still unvalidated. Do not parallel an external supply into the interface.
5. Capture serial and host-side diagnostics for the same login attempt. A successful login/INQUIRY only establishes basic transport in that condition.
6. Verify a complete host-side Config ROM dump offline. Public redacted GUID fields prevent full bus-info CRC reproduction. Keep optical/calibration work separate from transport diagnosis.

Use the [bench matrix](../../research/firewire/matriz-bancada.csv). Follow the detailed plan for instrument limits, grounding, register-access limitations and hypothesis criteria. Earlier checklist versions remain in git history.
