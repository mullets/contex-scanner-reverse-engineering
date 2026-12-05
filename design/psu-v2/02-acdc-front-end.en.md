# 02 - AC-DC front-end for the PPQ-1003D replacement (intermediate bus + custom rail PCB)

Versão em português (principal): [02-acdc-front-end.md](02-acdc-front-end.md)

## Resumo (pt-BR)

- **Barramento intermediário: 24 V.** Os 24 V do scanner saem direto do barramento (com fusível e filtro LC), os 12 V / 3,3 V / 5,3 V saem de conversores buck na placa própria. Corrente no barramento cai pela metade (cerca de 5 A no teto de 117 W, contra cerca de 10 A em 12 V) e não é preciso boost; a perda de eficiência dos bucks 24 V -> 3,3 V é de poucos pontos e, com a carga real provavelmente bem abaixo de 117 W, custa poucos watts.
- **Principal: Mean Well HRP-150-24** - 156 W, PFC ativo, 85-264 Vca sem chave, hold-up 16 ms, sem carga mínima, limitação de corrente constante, 159 x 97 x 38 mm (cabe dentro do envelope da PPQ, 177,8 x 108 x 40 mm), garantia 5 anos. **R$ 539,78, 6 unidades em pronta entrega** na Mean Well Brasil (05/12/2026).
- **Alternativa: Mean Well UHP-200-24** - 201,6 W, 94 %, PFC, sem ventilador, 194 x 55 x 26 mm; precisa ser parafusada numa chapa metálica grande para entregar a potência nominal. R$ 474,97 (45 dias úteis) na Mean Well Brasil ou R$ 731,09 (chegada ~23/12) na fontesmeanwell.
- Opções em estoque se o espaço for maior: RSP-200-24 (R$ 467,76, 4 un., mas hold-up só 8 ms e 215 x 115 mm). Opção econômica: LRS-150F-24 (R$ 241,02, sem PFC). **Evitar LRS-150-24 comum**: tem chave 115/230 V - risco de queimar se ligada em 220 V na posição 115.
- Antes de comprar, medir o compartimento (comprimento, largura, altura livre, furos, distância até a entrada IEC) e a corrente real nos quatro trilhos.
- Instalação: fusível de ação retardada na entrada (ex.: T4A 250 V para 127 V), terra (FG) aterrado com terminal olhal no chassi, saída -V ligada ao chassi em um ponto só; corrente de fuga da fonte < 1 mA (HRP/RSP-200) e < 0,75 mA (UHP/LRS).

| Modelo | Potência (convecção) | PFC | Hold-up (plena carga) | Dimensões (mm) | Preço visto 05/12/2026 | Estoque |
|---|---|---|---|---|---|---|
| **HRP-150-24** (principal) | 156 W | sim | 16 ms | 159 x 97 x 38 | R$ 539,78 | 6 un. |
| **UHP-200-24** (alternativa) | 201,6 W (com chapa) | sim | 10 ms | 194 x 55 x 26 | R$ 474,97 / R$ 731,09 | 45 d.u. / ~23/12 |
| RSP-200-24 | 201,6 W | sim | 8 ms | 215 x 115 x 30 | R$ 467,76 | 4 un. |
| RSP-150-24 | 151,2 W | sim | 16 ms | 199 x 99 x 30 | R$ 444,83 | 4 un. |
| LRS-150F-24 | 156 W | não | 12 ms @115 V | 159 x 97 x 30 | R$ 241,02 | 20 d.u. |
| LRS-150-24 | 156 W | não (chave 115/230) | 35 ms @115 V | 159 x 97 x 30 | R$ 219,27 | 46 un. |

---

Research date: 5 Dec 2026. Labels: **VERIFIED** = read on the fetched page or PDF named; **UNVERIFIED** = search snippet only, or general engineering knowledge not checked against a source here; **ANALYSIS** = my reasoning. Prices are list prices seen that day, shipping excluded. 21 web searches plus about 20 page/PDF fetches.

Input context (from `research/psu/09-replacement-options-brazil.md`): PPQ-1003D rails 3.3 V 10 A, 5 V 10 A (trimmed to 5.3 V), 12 V 2 A, 24 V 0.3 A, 114.2 W rated, open frame 177.8 x 107.95 x 40 mm, JST VH connectors.

## 1. 12 V or 24 V intermediate bus

**Decision: 24 V.** All points ANALYSIS unless a source is given.

| Factor | 24 V bus | 12 V bus |
|---|---|---|
| Scanner 24 V rail (0.3 A) | Straight from bus through fuse + LC filter. Mean Well 24 V units hold +/-1 % to +/-1.5 % (VERIFIED, datasheets in section 2), tighter than the PPQ's +/-6 %. | Needs a boost converter. A plain boost has a DC path input -> inductor -> diode -> output, so it cannot limit a short on its output; needs a fuse or a load switch. |
| Scanner 12 V rail (2 A) | Buck 24 -> 12 V, about 50 % duty, easy, typically 93-96 % efficient. | Straight from bus. The bus then carries all the high-current buck input current plus the 12 V load. |
| 3.3 V / 5.3 V at up to 10 A each | Buck at 14-22 % duty. Switching losses are higher than with 12 V in; expect roughly 2-4 points lower efficiency at the same frequency. | Buck at 28-44 % duty, the "classic" point-of-load case, many parts. |
| Bus current at the 117 W ceiling (converters about 90 %) | about 5.4 A | about 10.8 A |
| Part availability | Plenty of 36-65 V-input synchronous bucks and controllers. Example: TI LM706x0, 65 V input, 10 A / 6 A, fixed 3.3/5/12 V or adjustable output (UNVERIFIED, search snippet of https://www.ti.com/lit/ds/symlink/lm70660.pdf). Controllers with external FETs (any 40-60 V part) cover 10 A comfortably. | Widest choice, including many 17-20 V-input integrated 10 A parts that do **not** work from 24 V. |
| Wiring / connectors | Half the current: the PPQ-style JST VH (about 7-10 A per pin family rating) is easy to stay within with 2 pins per polarity. | 11 A needs 2-3 pins per polarity or a screw terminal. |
| Fault: shorted high-side switch in the 3.3 V buck | 24 V on 3.3 V logic: destructive. | 12 V on 3.3 V logic: also destructive. |

Reasoning:

- The losses that matter are set by the real load, which is probably far below 117 W. At, say, 40 W of 3.3/5.3 V load, a 3-point efficiency difference is about 1.5 W. That is less than the avoided boost stage's own loss and is not a thermal issue.
- A buck-only design (24 -> 12, 24 -> 5.3, 24 -> 3.3) has one converter type, short-circuit-limited outputs everywhere (current-mode bucks with hiccup), and one point to fuse per rail. A 12 V bus would need one boost (weakest stage for faults) and would put the bus supply's own 12 V tolerance and noise straight onto the 12 V rail.
- The "shorted switch" hazard exists for **either** bus voltage, so the custom PCB needs per-rail overvoltage protection anyway (crowbar SCR or TVS + fuse, or an eFuse/OV-cutoff on each rail). This is a requirement for the PCB design, not a reason to choose 12 V.
- Motor or lamp loads on the scanner's 24 V rail (if any) draw their peaks straight from the 24 V bus supply, which has 105-140 % overload headroom (VERIFIED, datasheets section 2), rather than from a small boost.
- Downside to manage: the 24 V scanner rail shares the bus with the buck input ripple. Fit a small LC (or ferrite + bulk cap) and a fuse (about 1 A) between the bus and the scanner's 24 V pin.

## 2. Shortlist (sold in Brazil, seen 5 Dec 2026)

Sellers: **Mean Well Brasil / LRI** (meanwellbrasil.com.br, official distributor, 3 % off by PIX, free shipping above R$ 500) and **fontesmeanwell.com.br** (MCEIG). Stock texts and prices VERIFIED on the product pages listed. The output current range of every unit below starts at 0 A, so **no minimum load** (VERIFIED in each datasheet/product table, except UHP-200 whose datasheet has no current-range row; its product page also shows none - treat "no minimum load" as UNVERIFIED for UHP-200, though Mean Well single-output units normally have none).

### 2.1 Mean Well HRP-150-24 (recommended primary)

Datasheet: https://www.meanwell.com/Upload/PDF/HRP-150/HRP-150-SPEC.PDF (VERIFIED). Shop: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-acdc-saida-unica-24v-6-5a-156w (VERIFIED: R$ 539,78, PIX R$ 523,59, "Pronta entrega: 6 unidades").

- 24 V 6.5 A, 156 W, range 0-6.5 A, adjust 21.6-28.8 V, ripple 150 mVp-p, tolerance +/-1.5 %.
- 85-264 VAC full range (no switch), active PFC (PF > 0.99 at 115 VAC), efficiency 88 %.
- Hold-up 16 ms at 115 and 230 VAC; setup 3000 ms, rise 50 ms.
- Inrush 35 A at 115 VAC / 70 A at 230 VAC (cold start); leakage < 1 mA at 240 VAC.
- Overload 105-135 %, **constant current limiting** (not hiccup); OVP 30-34.8 V latching; OTP auto-recover.
- Free-air convection, no fan. Derating: 100 % up to 40 C, 75 % at 50 C, 50 % at 60 C; 75 % at 85 VAC input, 100 % from 100 VAC.
- Safety UL62368-1, TUV EN62368-1, AS/NZS62368.1. EMC EN55032 class B, heavy-industry immunity.
- 159 x 97 x 38 mm, 0.61 kg, 6 x M3 (both sides), screw terminal block (L, N, FG, 2x -V, 2x +V), remote sense connector (HRS DF11).
- 5-year warranty.
- ANALYSIS: constant-current limiting is friendlier than hiccup when several buck converters with large input capacitors start together; remote sense lets the bus be regulated at the PCB input.

### 2.2 Mean Well UHP-200-24 (recommended alternative)

Datasheet: https://meanwell.lri.com.br/docs/datasheets/uhp/uhp-200-spec.pdf (VERIFIED, file dated 2025-08-01). Shops: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-slim-com-caixa-fechada-chaveada-24v-8-4a-201w-com-pfc (VERIFIED: R$ 474,97, PIX R$ 460,72, "Sob encomenda: 45 dias úteis"); https://www.fontesmeanwell.com.br/fontes-fechadas-colmeia/uhp/uhp-200/uhp-200-24-fonte-chaveada-fechada-202w-90-264vca127-370vcc-saida-24v-8-4a-mean-well (VERIFIED: R$ 731,09, arrival around 23/12).

- 24 V 8.4 A, 201.6 W, adjust 22.8-25.2 V, ripple 240 mVp-p, tolerance +/-1 %.
- 90-264 VAC, PFC, efficiency 94 %.
- Hold-up 10 ms; setup 3000 ms at 115 VAC.
- Inrush 40 A at 115 VAC / 80 A at 230 VAC cold start (10 % tolerance); leakage < 0.75 mA.
- Overload 110-140 %, hiccup; OVP 26.4-31.2 V latching.
- Fanless, 200 W convection; derating 100 % up to 50 C, 80 % at 60 C, 62 % at 70 C; 74 % at 90 VAC, 100 % from 110 VAC.
- **Mounting condition**: the derating curve and static characteristic assume the unit is bolted to the centre of a flat aluminium plate of about 300 x 300 mm (or a cabinet panel of the same size). Without the plate a separate, lower curve applies (VERIFIED, installation page of the datasheet).
- Safety UL 62368-1, TUV EN62368-1, EN60335-1, EN61558; IEC 60950-1 via BIS.
- 194 x 55 x 26 mm, 0.468 kg, 4 x M3 holes (dia 3.3), DEGSON screw terminals (AC) and Mean Well barrier terminals (DC); optional UHP-200R with DC-OK.
- ANALYSIS: if the PSU bay is a steel wall of the scanner chassis, that wall acts as the plate; still measure the case temperature (Tc point marked on the case) at worst load.

### 2.3 Mean Well RSP-200-24 (in stock, larger)

Datasheet: https://www.meanwell.com/Upload/PDF/RSP-200/RSP-200-SPEC.PDF (VERIFIED). Shops: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-com-caixa-fechada-saida-unica-e-funcao-pfc-24v-8-4a-201-6w (VERIFIED: R$ 467,76, PIX R$ 453,73, "só restam 4 unidades"); fontesmeanwell R$ 655,80, to order, about 23/12 (VERIFIED, related-products block on the UHP page above).

- 24 V 8.4 A, 201.6 W, range 0-8.4 A, adjust 20-26.4 V, ripple 150 mVp-p.
- 88-264 VAC, PFC, efficiency 89.5 %.
- **Hold-up only 8 ms**; setup 3000 ms at 115 VAC.
- Inrush 20 A at 115 VAC / 40 A at 230 VAC; leakage < 1 mA.
- Free-air convection; 100 % to 45 C, 95 % at 50 C, 70 % at 60 C; 75 % at 88 VAC, 100 % from 100 VAC.
- Safety UL62368-1, TUV EN62368-1, IEC 60950-1 (BIS).
- 215 x 115 x 30 mm, 0.72 kg, 4 x M4 both sides, 9-position terminal block.

### 2.4 Mean Well RSP-150-24

Shop with full spec table: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-com-caixa-fechada-e-funcao-pfc-24v-6-3a-151-2w (VERIFIED: R$ 444,83, PIX R$ 431,49, "só restam 4 unidades").

- 24 V 6.3 A, 151.2 W, adjust 22.8-26.4 V, 85-264 VAC, PFC, 89 %.
- Hold-up 16 ms; setup 600 ms.
- Inrush 45 A at 230 VAC; **leakage < 2 mA** (highest of the list).
- Constant-current overload; remote ON/OFF (CN1).
- 199 x 99 x 30 mm. Derating curve not read (UNVERIFIED).

### 2.5 Mean Well LRS-150F-24 and LRS-150-24 (budget, no PFC)

- LRS-150F-24: https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-156w-24v-60-5a-perfil-1u (VERIFIED: R$ 241,02, PIX R$ 233,79, 20 working days). 85-264 VAC full range, no PFC, 89 %, hold-up 16 ms at 230 / 12 ms at 115 VAC, inrush 60 A at 230 VAC, leakage < 0.75 mA, hiccup overload, 159 x 97 x 30 mm.
- LRS-150-24: https://www.meanwellbrasil.com.br/fontes-acdc/fonte-com-caixa-fechada-154w-24v-60-5a-perfil-1u (VERIFIED: R$ 219,27, PIX R$ 212,69, 46 units ready). Datasheet https://meanwell.lri.com.br/docs/datasheets/lrs/lrs-150-spec.pdf (VERIFIED): input **85-132 / 170-264 VAC selected by switch**, hold-up 35 ms at 115 VAC, leakage < 0.75 mA, 100 % to 50 C, 75 % at 60 C, 159 x 97 x 30 mm.
- ANALYSIS: the selector switch is a real hazard in a building that has both 127 V and 220 V sockets; a unit left on "115" and plugged into 220 V is destroyed. Prefer LRS-150F if a budget unit is wanted.

### 2.6 Seen but not shortlisted

| Unit | Why not | Source |
|---|---|---|
| EPP-200-24 (open frame, PFC, 94 %, 101.6 x 50.8 x 29 mm, JST VH, internal T4A fuses) | "Indisponível" at LRI; only 141.6 W by convection, 201.6 W needs 10 CFM; hold-up 12 ms | https://www.meanwellbrasil.com.br/fontes-acdc/fonte-chaveada-acdc-24v-8-4a-202w and https://meanwell.lri.com.br/docs/datasheets/epp/epp-200-spec-spec.pdf (VERIFIED) |
| EPP-150-24 (open frame) | "Indisponível"; 100.8 W convection, 150 W needs 20 CFM; leakage < 2 mA | https://www.meanwellbrasil.com.br/fontes-acdc/driver-de-led-de-tensao-constante-24v-6-25a-150w-com-funcao-pfc-de-saida-unica-de-chassi-aberto (VERIFIED) |
| HRP-200-24 | R$ 695,63 at LRI (stock text not read); R$ 1.049,28 at fontesmeanwell | LRI search page https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=HRP-200-24 (VERIFIED price) |
| HRPG-200-24 (with 5 VSB) | R$ 734,95 LRI; price | same LRI search family (VERIFIED) |
| MSP-200 / MPS-200-24 (medical) | R$ 839,66 (MSP-200-12) / R$ 758,95; no benefit here | https://www.meanwellbrasil.com.br/loja/busca.php?loja=1288259&palavra_busca=200-12 (VERIFIED) |
| Delta PMT-24V150W2CA | R$ 631,99 at Auriomtec, 0 local stock, 15-day lead; no PFC, 85.8 % | https://auriomtec.com.br/produtos/86389 (VERIFIED) |
| TDK-Lambda (LS150/LS200, CUS200M), Phoenix, Siemens SITOP | No Brazilian retail page with a price surfaced for 150-200 W chassis types; DIN-rail Phoenix/SITOP units found are 480-960 W | searches only (UNVERIFIED) |

12 V counterparts are priced the same: RSP-200-12 is R$ 467,76 at LRI, 45 working days (VERIFIED, https://www.meanwellbrasil.com.br/fontes-acdc/fonte-de-saida-unica-de-200w-com-funcao-pfc). Price does not decide the bus voltage.

## 3. Fit against the compartment

Reference envelope: PPQ-1003D open frame 177.8 x 107.95 x 40 mm (VERIFIED, file 09).

| Unit | L x W x H (mm) | Fits inside PPQ envelope? | Mounting |
|---|---|---|---|
| HRP-150-24 | 159 x 97 x 38 | yes (18.8 mm spare length, 11 mm spare width, 2 mm spare height) | 6 x M3, both sides |
| LRS-150(F)-24 | 159 x 97 x 30 | yes | side/bottom screw holes (detail not read) |
| UHP-200-24 | 194 x 55 x 26 | no: 16 mm longer, but half the width | 4 x M3 on base, needs plate contact |
| RSP-150-24 | 199 x 99 x 30 | no: 21 mm longer | not read |
| RSP-200-24 | 215 x 115 x 30 | no: 37 mm longer, 7 mm wider | 4 x M4 both sides |
| EPP-200-24 | 101.6 x 50.8 x 29 | yes, with room for the rail PCB beside it | 4 x 3.3 mm holes on the PCB corners |

ANALYSIS: the custom rail PCB also needs space (estimate 100 x 80 mm for four bucks with connectors). The HRP-150 in the PPQ footprint leaves little room, so the PCB will probably need another location, or a stacked bracket.

**What the owner must measure (with photos and a ruler):**
1. Usable length, width and height of the bay, including the clearance to the lid and to any cable that crosses it.
2. Hole positions of the PPQ mounting standoffs (centre-to-centre) and whether they are on a steel or plastic surface.
3. Whether the bay floor is bare metal (for the UHP plate requirement and for earthing).
4. Distance and route from the IEC inlet / mains switch to the bay, and where the current earth lead is screwed.
5. A spot for the rail PCB (about 100 x 80 x 25 mm) within 20-30 cm of the scanner's power connectors.
6. Airflow: is there a fan near the bay, and which way it blows; the ambient temperature inside the closed scanner after an hour of scanning (a thermocouple taped to the PPQ area).
7. Real current on each rail (clamp meter or shunt) in standby, idle, and while scanning; this decides 150 W vs 200 W.

## 4. Installation: inrush, leakage, earthing, fuse, IEC inlet

- **Mains in São Paulo** is usually 127 V (file 09). All units above are rated at 115 VAC with full power from 100-110 VAC up (VERIFIED, input derating tables), so 127 V is fine; use the 115 VAC inrush figures: 20 A (RSP-200), 35 A (HRP-150), 40 A (UHP-200). The 230 VAC figures (40-80 A) apply on 220 V circuits.
- **Fuse**: Mean Well notes that the supply is a component to be installed in end equipment (VERIFIED, note 5 of RSP-200/HRP-150 datasheets), so the scanner's own inlet fuse remains the equipment fuse. Typical input current at 115 VAC full load is 1.7-2.5 A (VERIFIED). ANALYSIS: a 5 x 20 mm **time-lag (T)** fuse, T3.15A or T4A 250 V, in the IEC inlet fuse drawer suits a 150-200 W unit at 127 V; check the melting I2t of the chosen fuse against the inrush pulse (about 35-40 A for a few ms), as fuse-selection guides recommend checking the fuse's nominal melting I2t against the inrush (UNVERIFIED snippet, https://nationalfuse.com/wp-content/uploads/2023/03/Fuseology-Design-Guide.pdf; and time-lag fuses are suited to power-supply inrush, UNVERIFIED snippet, https://my.avnet.com/abacus/resources/article/five-criteria-for-fuse-selection/). Do not use a fast (F) fuse. Read the rating already printed on the scanner's inlet before changing anything.
- **IEC inlet**: keep the scanner's existing C14 inlet (with fuse drawer and filter if fitted). Wire L and N with 0.75-1.0 mm2 mains-rated wire, crimped ring or fork lugs on the PSU terminal block, and sleeve the inlet tabs. Keep mains wiring away from the low-voltage harness.
- **Earthing**: connect the PSU FG terminal to the chassis protective-earth point with a green/yellow wire, ring lug and serrated washer, as short as possible; the scanner's mains earth lead must stay connected to the same stud. ANALYSIS: the PSU case is not a reliable earth through its mounting screws alone.
- **Output ground**: Mean Well outputs are floating, with O/P-FG withstand of 0.5 kVAC (RSP, HRP, EPP) or 1.25 kVAC (UHP, LRS) (VERIFIED). ANALYSIS: bond -V to chassis at **one** point (preferably where the original PPQ COM met the chassis, if it did) so the scanner logic reference is the same as before; do not create a second bond at the PCB.
- **Leakage (touch) current**: < 0.75 mA (UHP, LRS), < 1 mA (HRP, RSP-200), < 2 mA (RSP-150, EPP-150) at 240 VAC (VERIFIED). ANALYSIS: at 127 V these roughly halve. Leakage from any line filter in the scanner adds to this; the protective earth must be intact before power-up. For pluggable class I equipment, IEC 62368-1 allows a protective-conductor current up to 3.5 mA without special marking (UNVERIFIED, general knowledge).
- **Hold-up**: datasheet figures are at full load. ANALYSIS: at a lighter real load the bulk capacitor lasts longer, so even the RSP-200's 8 ms would stretch; the HRP-150's 16 ms at full load is the comfortable choice for brief mains dips.
- **Start-up delay**: HRP-150, UHP-200 and RSP-200 quote 3000 ms setup at 115 VAC (VERIFIED). The custom PCB starts after the bus is up, so the scanner sees rails about 3 s after the switch, versus about 1-2 s for the PPQ (UNVERIFIED for PPQ). Check that the scanner firmware does not time out.
- **Protections to coordinate**: bus OVP is latching on all units (VERIFIED); the rail PCB needs per-rail fuses and OVP (section 1).

## 5. Recommendation

- **Primary: Mean Well HRP-150-24.** In stock in Brazil today at R$ 539,78. Active PFC, full-range input with no switch, 16 ms hold-up, no minimum load, constant-current overload, remote sense, 5-year warranty, and the only PFC unit that fits inside the PPQ's own footprint. Limit: 156 W derates to 75 % (117 W) at 50 C ambient, so it is right only if the measured load plus converter losses stays under about 110 W at the bay temperature. This is likely, given the PPQ rating of 114 W.
- **Alternative: Mean Well UHP-200-24.** Pick it if the measurement shows more than about 100 W, or a hot bay, and the bay has 194 mm of length and a metal surface to bolt to: 94 % efficient, 201.6 W fanless, < 0.75 mA leakage. Lead time is 45 working days at LRI (R$ 474,97), or about 23/12 at fontesmeanwell (R$ 731,09).
- In-stock fallback if space allows: RSP-200-24 (R$ 467,76, 4 units), accepting the 8 ms hold-up.

## 6. Not confirmed

- Real rail currents and bay dimensions (owner to measure, section 3).
- UHP-200 minimum load (no current-range row in the datasheet), RSP-150 and LRS-150F derating curves, LRS mounting hole positions.
- HRP-200-24 stock at LRI; any TDK-Lambda / XP / Cosel 150-200 W unit with a Brazilian retail price.
- The exact fuse rating and inlet type currently fitted to the HP 815mfp / Contex GB67M.
- The LM706x0 example is from a search snippet only; the actual buck parts are chosen in the PCB design step.
