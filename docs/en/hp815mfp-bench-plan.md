# HP Designjet 815mfp — updated bench plan

*Translated from [docs/pt-BR/hp815mfp-roteiro-de-bancada.md](../pt-BR/hp815mfp-roteiro-de-bancada.md).*

> **Update, Dec 2026:** historical plan from 7 Dec. The scanner now works (FireWire at S100, ATX supply, JETimage). See [status, Dec 2026](hp815mfp-status-2026-12.md).

Updated on 7 Dec 2026 after the console logs. Detailed plan: [power and FireWire chipset](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) (Portuguese). [State left on the bench](../pt-BR/hp815mfp-resumo-2026-12-07.md). No step below was carried out by this documentation review.

1. Keep backups and the identity of the set. Keep the original panel and DIP switches. Boot can rewrite the PMB automatically; a text capture does not replace a full backup.
2. With everything off, inspect connectors, oxidation and returns; map the IMDB's local points before measuring chip pins.
3. Measure supply → J18 → IMDB input/local. Separate drops on the positive and on the return. Capture start-up and, once points are identified, the local core and resets.
4. Use the DSO152 for slow rise/fall only: it is single-channel and 200 kHz. Do not infer simultaneous sequences from separate captures, nor rule out fast noise from a clean screen. Clock and FireWire signals need other equipment.
5. Compare PPQ → checked reference under load → PPQ, without changing boards/cables/host/firmware. The proposed DC-DC supply needs a protection review before connecting it to the scanner. Do not parallel an external supply on the IMDB.
6. Capture the console and host diagnostics in the same attempt. A successful login/INQUIRY shows basic transport in that condition; it does not certify the whole scanner. No login on the console does not prove no transmission from the host.
7. Check the host's full ROM read offline and keep the CRC hypothesis open without reflashing firmware. Only then treat camera A, white reference and calibration as a separate front.

Fill in the [matrix](../../research/firewire/matriz-bancada.csv), including negative results and instrument limits. Measure only the secondary and confirmed GND points. Do not follow the old primary-discharge procedure: this task needs no work on the primary. No reseating power while energised, swapping camera slots, probing differential pairs with a ground clip or forcing a manual reset.

The previous plan from 5–6 Dec remains in git history. It was replaced because it assumed a four-channel instrument, kept conclusions older than that day's logs and suggested interventions incompatible with the still unmapped configuration.
