# Shopping at Santa Ifigênia (7 Dec 2026)

*Translated from [docs/pt-BR/compras-santa-ifigenia.md](../pt-BR/compras-santa-ifigenia.md). Santa Ifigênia is São Paulo's electronics street.*

Take the original flat cable and the old harness to check type and length at the shop.

| Item | Qty | Note |
|---|---|---|
| Grey 50-way flat cable, 28 AWG, 1.27 mm pitch | 2 m | CBIA J501 = 2 × 25 (manual FSG/MTM/002 Fig. 3-2); J13–J16 counted in the photo = 25 pairs |
| Female IDC 2x25, 2.54 mm, with strain relief | 4 | crimp straight, pin 1 to pin 1, red wire on the same side |
| 18 AWG wire (0.75 mm² is fine; **not** 1.0 mm²) | 2 m per colour, 4 m of black | black GND, orange 3.3 V, red 5.3 V, yellow 12 V, brown 24 V |
| Mini-Fit 2x4 housing (Molex 5557-08R) + 5556 terminals 18–24 AWG | 2 housings, 20 terminals | J18 plug; prefer genuine Molex |
| JST VH 3.96 mm 5- and 8-way housings + VH 18–22 AWG terminals | 2 of each, 20 terminals | PPQ side; compare with the old plug |
| Mini-Fit/VH ratchet crimper (SN-58B type) and Mini-Fit extractor | 1 | if not already owned |
| Thin heat-shrink | — | |
| USB stick ≥ 8 GB | 1 | Xcode 3.2.6 or Ubuntu i386 for the iMac |

Note: the camera cable may not be the cause of 40-76. The main hypothesis (test log, 7 Dec) was camera FPGA package 0026 (Altera) with CBIA cameras (which need 0018, Xilinx). Details in `../pt-BR/hp815mfp-registro-de-testes.md`. Fuller list with links: `research/noite-2026-12-06/28-compras-chicotes.md`.
