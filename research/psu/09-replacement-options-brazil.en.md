# 09 - Replacement and fallback options for the Mean Well PPQ-1003D (Brazil)

Versão em português (principal): [09-replacement-options-brazil.md](09-replacement-options-brazil.md)

## Resumo (pt-BR)

- Não existe hoje, na linha Mean Well, uma fonte "drop-in" com as mesmas quatro saídas da PPQ-1003D (3,3 V / 5 V / 12 V / 24 V); a PPQ-1003 não aparece nas listas oficiais de EOL/descontinuados, mas não achei nenhuma loja brasileira vendendo.
- Opção mais limpa com estoque no Brasil: **QP-150-3B** (5 V 10 A ajustável 4,75-5,5 V, 3,3 V 10 A ajustável, 12 V 5 A) **+ RS-15-24** para os 24 V: cerca de **R$ 1.016**. Atenção: exige carga mínima de 3 A em 5 V e 0,4 A em 12 V.
- Opção mais barata e mais flexível: **quatro fontes simples** (LRS-50-5 ou EPS-65-5, LRS-50-3.3, RS-25-12, RS-15-24): cerca de **R$ 496**, todas com ajuste e sem carga mínima; a ordem de subida das tensões deixa de ser garantida.
- Opção intermediária: **RT-125D** (5/24/12 V) **+ LRS-50-3.3**: cerca de **R$ 523**, mas os 24 V pedem 0,4 A de carga mínima.
- A fonte ATX nunca vai cumprir o manual sozinha: a norma ATX permite 4,75-5,25 V e 3,135-3,465 V, ou seja, 5,3 V está fora da faixa. Dá para melhorar (fio de sense de 3,3 V ligado no conector da placa, cabos curtos e grossos, conversor buck 12 V -> 5,3 V, boost 12 V -> 24 V), por menos de R$ 100, mas é solução de bancada.
- Quase tudo na Mean Well Brasil (LRI) está "sob encomenda" (20 a 45 dias úteis); em estoque em 05/12/2026: QP-150-3B (3 un.), RS-15-24 (77 un.), RT-125D (1 un.).
- Não confirmei: consumo real do scanner em cada trilho, preço/estoque da PPQ-1003D na Mouser Brasil, e se o CH4 da QP-150 aceita inversão de polaridade.

| Opção | Itens | Preço visto (05/12/2026) | Disponibilidade | 5 V chega a 5,3 V? | Principal risco |
|---|---|---|---|---|---|
| A. PPQ-1003D nova | 1 | não encontrado no Brasil | - | sim (4,75-5,5 V) | sem oferta local |
| B. QP-150-3B + RS-15-24 | 2 | R$ 922,91 + R$ 92,82 = R$ 1.015,73 | ambos em estoque | sim | carga mínima 3 A em 5 V; caixa maior |
| C. 4 fontes simples | 4 | R$ 495,60 | 3 itens sob encomenda | sim | sequência de partida; 4 x mais fiação |
| D. RT-125D + LRS-50-3.3 | 2 | R$ 379,11 + R$ 143,91 = R$ 523,02 | RT-125D 1 un.; LRS 20 dias úteis | sim | carga mínima 0,4 A em 24 V; chave 115/230 V |
| E. ATX + módulos | ATX existente + buck + boost | < R$ 100 em módulos | imediato | só com buck a partir do 12 V | ruído, sem proteção, fora de norma |

---

Date of research: 5 Dec 2026. Labels: **VERIFIED** = read on a fetched page; **UNVERIFIED** = search snippet only; **ANALYSIS** = my own engineering reasoning, not a sourced fact.
24 distinct web searches were run (English and Portuguese). Prices are list prices seen that day, without shipping.

## 1. Reference: what the PPQ-1003D actually is

Source: Mean Well PPQ-1003 datasheet (file title PPQ-1003-20150717), https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf - VERIFIED. The same file is still served at https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF (VERIFIED: HTTP 200, same title).

| Channel | Rated | Current range (min-max) | Adjust | Tolerance |
|---|---|---|---|---|
| CH1 3.3 V | 10 A | 0-15 A | 3.14-3.63 V | +/-3 % |
| CH2 5 V | 10 A | **2**-15 A | 4.75-5.5 V | +/-3 % |
| CH3 12 V | 2 A | **0.2**-3 A | none | +7/-2 % (as printed) |
| CH4 24 V | 0.3 A | 0-1 A | none | +/-6 % |

- 114.2 W rated, 90-264 VAC, active PFC, 76.5 % efficiency.
- Full power needs 17 CFM forced air; convection only gives about 70 % up to 40 C.
- OVP: 3.3 V at 3.6-4.3 V, 5 V at 5.75-6.75 V, latching (re-power to recover).
- 177.8 x 107.95 x 40 mm open frame.
- Connectors are JST VH family (mating housing VHR, terminal SVH-21T-P1.1): 3-pin AC, 5-pin (V2 x3, V3, V4), 8-pin (V1 x3, COM x5).
- ANALYSIS: 5 V has a 2 A minimum load and 12 V a 0.2 A minimum. A scanner in standby that draws less can push the unregulated 12 V / 24 V out of tolerance; worth checking before condemning the unit.
- ANALYSIS: the 5 V trim reaches 5.5 V, so 5.3 V at the board is inside the adjust range, with roughly 0.45 V of margin below the lowest OVP point.

## 2. Mean Well's official replacement advice

- PPQ-100 / PPQ-1003 is **not listed** on Mean Well's End-of-Life page (https://www.meanwell.com/EndOfLife.aspx) nor on the Discontinued page (https://www.meanwell.com/DiscontinuedProducts.aspx) - VERIFIED 5 Dec 2026. The only quad family on the EOL page is QP-200 (EOL 2025.07, replacement QP-320).
- No official cross-reference for PPQ-100 was found, because the series is not declared obsolete. I could not open Mean Well's own product page to read a status flag.
- I found no evidence that an "RPQ" quad series exists. The medical open-frame multi-output family is RPT-60/RPT-75 (triple), whose currents are far below 10 A (UNVERIFIED, RS snippets: https://uk.rs-online.com/web/p/switching-power-supplies/0200027).

## 3. Current Mean Well candidates

### 3.1 Quad-output, with PFC (closest in concept)

**QP-150 series** - official datasheet dated 2024-09-02, https://www.meanwell.com/Upload/PDF/QP-150/QP-150-SPEC.PDF - VERIFIED.

| Model | CH1 | CH2 | CH3 | CH4 |
|---|---|---|---|---|
| QP-150-3B | 5 V 10 A (3-15 A) | 3.3 V 10 A (0-15 A) | 12 V 5 A (0.4-5 A) | -12 V 0.6 A (0-1 A) |
| QP-150-3D | 5 V 10 A (3-15 A) | 3.3 V 10 A (0-15 A) | 24 V 2.5 A (0.3-3 A) | -12 V 0.6 A (0-1 A) |

- Adjust: CH1 4.75-5.5 V, CH2 3.14-3.63 V. OVP CH1 5.75-6.75 V, CH2 3.8-4.4 V.
- 90-264 VAC, PFC, hiccup overload, 199 x 99 x 50 mm enclosed, screw terminal block, 0.93 kg, convection cooled.
- No single QP-150 model gives +12 V and +24 V together with 3.3 V and 5 V.
- **QP-150-3B + a small 24 V supply** covers every rail with margin. ANALYSIS: this is the best "one main supply" route.
- **QP-150-3D alone** only works if CH4 can be flipped to +12 V and the scanner needs under about 0.6-1 A on 12 V. The older QP-100 datasheet states that CH4 polarity is selectable (VERIFIED for QP-100, https://media.soselectronic.com/KatList/Meanwell/QP-100.pdf); the features list of the QP-150 PDF was unreadable in my extraction, so this is UNVERIFIED for QP-150.
- Risk: 5 V minimum load is **3 A** (PPQ needs 2 A) and 12 V / 24 V minimum is 0.3-0.4 A.

**QP-100-3 series** (same source as above, VERIFIED): QP-100-3B is 5 V 8 A (2-10 A) / 3.3 V 8 A / 12 V 2.2 A (0.3-3 A) / -12 V 0.6 A; QP-100-3D is 5 V 8 A / 3.3 V 8 A / 24 V 1.3 A / -12 V 0.6 A; same adjust ranges; 199 x 99 x 50 mm. Rated 8 A instead of 10 A. Not found on sale in Brazil.

### 3.2 Triple/quad without 3.3 V (needs an extra 3.3 V supply)

**RT-125D** - https://www.mouser.com/datasheet/2/260/RT-125-spec-40862.pdf - VERIFIED.
- 5 V 8 A rated (range 2-15 A), 24 V 3 A (range **0.4**-4 A), 12 V 2 A (range 0.1-2 A); 136 W total.
- Only CH1 adjustable, 4.75-5.5 V. 5 V tolerance +/-2 %.
- Input 88-132 / 176-264 VAC **selected by switch**, no PFC. 199 x 98 x 38 mm, screw terminals.
- ANALYSIS: the scanner's 24 V load (PPQ rating 0.3 A) is probably below the 0.4 A minimum, so a bleeder resistor (about 68 ohm rated 25 W, dissipating roughly 8.5 W) or a separate 24 V supply may be needed.

**RQ-125D** - 5 V 8 A, 12 V 2.5 A, 24 V 2 A, -12 V 0.5 A, 124 W, switch-selected input (seller page, VERIFIED for those headline figures: fontesmeanwell URL in section 4). Adjust range and minimum loads were not read - UNVERIFIED.

### 3.3 Single-output building blocks

| Model | Output | Current range | Adjust | Size / connector | Source |
|---|---|---|---|---|---|
| LRS-50-5 | 5 V 10 A | 0-10 A | 4.5-5.5 V | 99 x 82 x 30 mm, screw terminals | VERIFIED, https://www.meanwell.com/Upload/PDF/LRS-50/LRS-50-SPEC.PDF |
| LRS-50-3.3 | 3.3 V 10 A | 0-10 A | 2.97-3.6 V | same | same |
| EPS-65-5 | 5 V 11 A | 0-12 A | 4.75-5.5 V | open frame 101.6 x 50.8 x 29 mm, JST B4P-VH output | VERIFIED, https://www.meanwell.com/Upload/PDF/EPS-65/EPS-65-SPEC.PDF |
| EPS-65-3.3 | 3.3 V 11 A | 0-12 A | 3.1-3.6 V | same | same |
| RS-25-12 | 12 V 2.1 A | 0-2.1 A | 10.8-13.2 V | 78 x 51 x 28 mm | VERIFIED on seller page (section 4) |
| RS-15-24 | 24 V 0.625 A | - | 22-27.6 V | 62.5 x 51 x 28 mm | VERIFIED on seller page (section 4) |

- All of these have **no minimum load**, which removes the PPQ/QP/RT weak point.
- LRS-50 note 7: at 0-50 % load the 3.3 V and 5 V models run in burst mode and ripple can exceed the specification (VERIFIED). ANALYSIS: for a CCD camera rail the EPS-65 or an added LC filter is the safer choice.
- EPS-65 low-voltage PCB models derate above 30 C ambient (83 % at 40 C, 67 % at 50 C) - VERIFIED.
- EPS-65 uses the same JST VH connector family as the PPQ, so the existing crimp contacts and housings style can be reused.
- The Brazilian seller page shows the EPS-65-5 adjust range as 4.75-5.75 V; the official datasheet says 4.75-5.5 V. Trust the datasheet.

## 4. What is actually sold in Brazil (seen 5 Dec 2026)

Seller 1: **Mean Well Brasil / LRI** (meanwellbrasil.com.br) - presents itself as official distributor, issues Brazilian NF-e, ships nationwide, free shipping from R$ 500, 3 % off by PIX. All VERIFIED on the fetched product pages.

| Part | Price | Stock text on page | URL |
|---|---|---|---|
| PPQ series | - | store search for "PPQ" returns no product | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=PPQ |
| QP-150-3B | R$ 922,91 (PIX R$ 895,22) | ready to ship, 3 units left | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-de-saida-quadrupla-150w-3-3v-10a-5v-10a-12v-5a-12v-0-6a-pfc |
| QP-150-3D | R$ 922,91 (PIX R$ 895,22) | to order, 45 working days | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-quadrupla-5v-15a-3-3v-15a-24v-3a-12v-1a-150-2w |
| RT-125D | R$ 379,11 (PIX R$ 367,74) | 1 unit in stock | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-tripla-5v-8a-24v-3a-12v-2a-136w |
| LRS-50-5 | R$ 143,91 (PIX R$ 139,59) | to order, 45 working days | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-de-saida-unica-50w-5v-10a |
| EPS-65-5 | R$ 137,12 (PIX R$ 133,01) | to order, 45 working days | https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-aberto-55w-5v-11a |
| LRS-50-3.3 | R$ 143,91 (PIX R$ 139,59) | 20 working days | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=LRS-50-3.3 |
| RS-50-3.3 | R$ 180,48 | 45 working days | same search page |
| RS-25-12 | R$ 114,96 (PIX R$ 111,51) | to order, 45 working days | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-unica-com-caixa-fechada-12v-20-1a-25w |
| RS-15-24 | R$ 92,82 (PIX R$ 90,04) | ready to ship, 77 units | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-unica-24v-0-625a-15w |

Seller 2: **fontesmeanwell.com.br** - also claims official distribution; free shipping to the Southeast; taxes calculated at checkout. VERIFIED on fetched pages.

| Part | Price | Stock text | URL |
|---|---|---|---|
| QP-150-3B | R$ 1.413,61 | to order, arrival about 23/12 | https://www.fontesmeanwell.com.br/qp-150-3b-fonte-chaveada-fechada-150w-90-264vca-127-370vcc-saidas-5v-10a-33v-10a-12v-5a-12v-0-6a-mean-well |
| QP-150-3D | R$ 1.413,61 | to order, arrival about 23/12 | listed on the same page |
| RQ-125D | R$ 551,36 | to order, arrival about 23/12 | https://www.fontesmeanwell.com.br/rq-125d-fonte-chaveada-fechada-124w-88-132-vca-176-264vca-248-373vcc-saida-5v-8a-12v-2-5a-24v-2a-12v-0-5a-mean-well |

Other channels:
- **Mouser**: a PPQ-1003D listing exists (Mouser no. 709-PPQ1003D). One regional page snippet said Mouser was not selling it in that visitor's region. Price, stock and Brazil availability could not be read (page blocked) - UNVERIFIED. https://www.mouser.in/ProductDetail/MEAN-WELL/PPQ-1003D?qs=V9a8iPeg90z%2FAhuwNVkZ8A%3D%3D
- **Mercado Livre**: has a Mean Well brand store (https://www.mercadolivre.com.br/loja/mean-well) but no PPQ-1003D listing surfaced in searches; listing pages are behind a captcha - UNVERIFIED.
- Farnell/Newark, RS and Proesi: no Brazilian listing for PPQ-1003D or QP-150 surfaced; not checked page by page.
- Other Brazilian sellers of RS-50-5 seen in results but not fetched: ofertaeletrica.com.br, Kabum, Amazon.com.br (one Amazon listing at R$ 1.041,51 for an RS-50-5 is clearly a grey import) - UNVERIFIED.

## 5. Multi-supply alternative (option C) - design notes

Shopping list: EPS-65-5 or LRS-50-5 (set to about 5.35-5.4 V at the supply so the board sees 5.3 V), LRS-50-3.3 or EPS-65-3.3, RS-25-12, RS-15-24. Total with the LRS pair: R$ 143,91 + 143,91 + 114,96 + 92,82 = **R$ 495,60**.

All points below are ANALYSIS unless a source is given.

- **Common ground**: each supply has an isolated, floating output, so the four negative terminals can be joined. Join them at one star point as close as possible to the scanner connector, not daisy-chained from supply to supply, so the 10 A return of the 5 V rail does not shift the 3.3 V reference.
- **Sequencing**: the PPQ derives all rails from one converter, so they rise together. Four independent units each have their own start delay: LRS-50 and EPS-65 quote 1000 ms at 230 VAC and 2000 ms at 115 VAC (VERIFIED in their datasheets), and São Paulo mains is normally 127 V, so expect the long figure and unit-to-unit spread.
- If the scanner logic dislikes 5 V arriving well before 3.3 V (or the reverse), symptoms would be intermittent failed starts. Mitigation: switch all four from the same AC switch, and if needed gate the DC rails with one relay or MOSFET stage that closes only after the slowest rail is up.
- **Power-down**: lightly loaded rails decay slowly. A bleeder on 12 V and 24 V keeps the decay order sensible.
- **Trim procedure**: adjust each supply while measuring at the scanner test points under load, not at the supply terminals.
- **OVP margin**: 5.4 V at the supply is below LRS-50-5 OVP (5.9-7.3 V) and EPS-65-5 OVP (5.6-6.75 V); the EPS margin is thin, so do not exceed about 5.45 V.
- **No PFC and no single enclosure**: the four units need a shared fused AC inlet, earth to every case/FG, and a cover, since LRS/RS units have exposed mains terminals.
- **Wiring**: at 10 A use at least 1.5 mm2 (AWG 16) per rail, doubled conductors for 5 V, 3.3 V and ground, as the PPQ does with three pins per rail.

## 6. Improving the ATX fallback (option E)

### Why the voltages are low at the board

- The ATX standard only requires +5 V within 4.75-5.25 V and +3.3 V within 3.135-3.465 V (VERIFIED, https://en.wikipedia.org/wiki/ATX). The manual's 5.3 V target is therefore **above** the ATX maximum; 4.98 V at 5V_CAM is a healthy ATX supply, not a faulty one.
- ANALYSIS: 3.16 V at the board is only just inside the ATX window and below the manual's 3.2 V minimum; 4.65 V on "+5" means about 0.3 V is being lost somewhere, either in the adapter harness and contacts or in an on-board element between the two measuring points.
- ANALYSIS: most ATX units regulate 5 V and 12 V together (or sense one mostly); a scanner that loads 5 V and 3.3 V heavily and 12 V lightly is the opposite of a modern PC, which pulls most power from 12 V (VERIFIED for the PC load pattern, same Wikipedia page), so the low-voltage rails tend to sit low.
- A minimum load on one or more rails may be required, depending on model; without it an ATX unit may output incorrect voltages or shut down (VERIFIED, same page).

### Fixes, cheapest first

1. **Use the 3.3 V sense wire.** The ATX connector's pin 13 carries a thin extra wire (brown) for remote sensing of the 3.3 V drop (VERIFIED, same page). Extend that wire to the 3.3 V pin of the scanner's Mini-Fit connector instead of leaving it joined at the ATX plug. ANALYSIS: this alone can lift 3.16 V to about 3.3 V.
2. **Shorten and double the harness.** Parallel all available red, orange and black wires, avoid extension adapters, re-crimp Mini-Fit contacts. The 24-pin Mini-Fit Jr is rated 9 A per pin (VERIFIED, same page), so 10 A needs at least two pins per rail.
3. **Load the 12 V rail.** ANALYSIS: a 12 V 21 W automotive lamp or a 6.8 ohm 25 W resistor (about 1.8 A) usually pulls a group-regulated 5 V rail up by 0.1-0.2 V. Measure before and after.
4. **Make 5.3 V from 12 V with an adjustable buck converter**, instead of trying to boost 5 V. ANALYSIS: boosting 5 V by 0.3 V at up to 10 A is not something cheap modules do well, while a 12 V to 5.3 V buck also adds useful load on 12 V. XL4016-based "300 W, 9 A" modules are sold in Brazil (https://www.eletrogate.com/modulo-conversor-de-tensao-dc-step-down-xl4016-300w - price not read; Mercado Livre snippets show about R$ 33-36 for "300 W 20 A" boards - UNVERIFIED). Treat the 9 A figure as a peak: plan on 5-6 A continuous per module with a heat sink, measure the scanner's real 5 V current first, and add an LC filter because ripple matters on the camera rail.
5. **Derive 24 V from 12 V with a small boost module.** An XL6009 adjustable step-up board costs R$ 10,90 (PIX R$ 10,36) at AutoCore Robótica (VERIFIED, https://www.autocorerobotica.com.br/modulo-xl6009-regulador-de-tensao-step-up-ajustavel-dc-dc). ANALYSIS: 24 V at 0.3 A is about 7 W, well inside what this board handles; set the voltage before connecting the scanner and put a fuse on its output.
6. **ATX or server units with adjustable rails**: I did not find a consumer ATX model with user trimmers sold in Brazil. ANALYSIS: some units have internal trim pots, but opening a mains supply to turn them is not something to recommend as a procedure; an industrial supply (sections 3-5) is the proper answer.

### Wiring and safety notes for the ATX route

- PS_ON# (pin 16, green) is pulled up to +5 V inside the supply and must be tied to ground to start it; PWR_OK goes high 100-500 ms later; +5VSB is live whenever mains is present (all VERIFIED, same page).
- ANALYSIS: use a switch between green and black rather than a permanent link, so the scanner is never left half-powered from +5VSB.
- An ATX supply is a bulk source, not a current-limited bench supply (VERIFIED, same page). ANALYSIS: its 12 V rail can deliver tens of amps into a fault, so fuse each rail near the supply (10-15 A on 5 V and 3.3 V, 3 A on 12 V, 1 A on 24 V).
- ANALYSIS: when a buck module feeds the 5 V input, the ATX 5 V wire must not also be connected to that pin; and the module's failure mode (shorted switch) puts 12 V on the 5 V rail, so add a crowbar or a 5.6 V TVS plus fuse on that rail.
- Keep the ATX case earthed and the scanner chassis bonded to the same earth.

## 7. Cost comparison (BRL, list prices seen 5 Dec 2026, shipping excluded)

| Option | Parts | Total | Meets manual limits? | Effort |
|---|---|---|---|---|
| A. New PPQ-1003D | 1 x PPQ-1003D | no Brazilian price found | yes, by design | drop-in |
| B. QP-150-3B + RS-15-24 | R$ 922,91 + R$ 92,82 | **R$ 1.015,73** | yes if 5 V load is at least 3 A | new harness to screw terminals, larger case |
| B2. QP-150-3D alone | R$ 922,91 | R$ 922,91 | only if CH4 can be made +12 V and 12 V load is small (unconfirmed) | as B, 45 working days |
| C. Four singles (LRS-50-5, LRS-50-3.3, RS-25-12, RS-15-24) | see section 5 | **R$ 495,60** | yes, every rail trimmed independently | most wiring; sequencing to validate |
| C2. Same with EPS-65-5 for 5 V | R$ 137,12 instead of R$ 143,91 | R$ 488,81 | yes | open frame, reuses JST VH style |
| D. RT-125D + LRS-50-3.3 | R$ 379,11 + R$ 143,91 | **R$ 523,02** | yes if 24 V sees 0.4 A (bleeder) | 115/230 V switch, no PFC |
| D2. RQ-125D + LRS-50-3.3 | R$ 551,36 + R$ 143,91 | R$ 695,27 | probably; limits not read | as D |
| E. ATX + sense wire + buck + boost | boost R$ 10,90; buck about R$ 35 (unverified); wire, fuses | roughly R$ 60-100 | 3.3 V and 24 V likely; 5.3 V only via buck | bench-grade, needs protection |

ANALYSIS - recommendation order if the original PPQ cannot be made reliable: C2/C for lowest cost and best trim control (order now because of the 20-45 working-day lead time), B if a single main unit that is in stock today matters more than price, E only as the temporary bridge while parts arrive.

## 8. What I could not confirm

- The scanner's real current on each rail. This decides whether the 3 A (QP-150), 2 A (RT-125, PPQ) and 0.4 A (24 V on RT-125) minimum loads are met, and whether one buck module is enough.
- Mean Well's own lifecycle flag for PPQ-1003D (product page not reachable); only its absence from the EOL and Discontinued lists was confirmed.
- Price, stock and shipping-to-Brazil status of PPQ-1003D at Mouser; Farnell/Newark, RS and Proesi were not checked individually.
- Whether QP-150 CH4 polarity is selectable like QP-100.
- RQ-125D adjust range and minimum loads; RPT-60/75 detailed ratings.
- Any Mercado Livre listing or price (captcha), and the buck-module price.
- Whether the scanner tolerates rails arriving in a different order or up to 2 s apart.
- Physical fit of any alternative inside the scanner's PSU bay, and the pinout of the 4-wire interface-board lead.
