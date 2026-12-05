# 08 - PCBWay fabrication and assembly, layout rules, cost and import (PSU v2)

Versão em português (principal): [08-pcbway-layout-cost.md](08-pcbway-layout-cost.md)

Research date: 5 Dec 2026. Board: about 127 x 76 mm, 4 layers, 3.3 V / 5.3 V synchronous bucks up to 10 A, 2-3 A buck/boost for 12/24 V, supervisors/sequencers, eFuses, JST VH 3.96 mm headers, screw terminals, LEDs, test points. Quantity 2-5 (turnkey).

Labels: **VERIFIED** = read by me on the page cited. **UNVERIFIED** = seen only in a search snippet or a third-party summary. **QUOTE-BOT** = number read from PCBWay's live quote form by a browser automation run on 5 Dec 2026 (I did not see the page myself; treat it as indicative). **ESTIMATE** = my own arithmetic or assumption.

## Resumo (pt-BR)

- A PCBWay atende a placa sem nada especial: 4 camadas, 2 oz por fora e 1 oz por dentro, ENIG, máscara verde, 1,6 mm. Em 2 oz, a trilha e o espaço mínimos são cerca de 7/8 mil (0,18/0,20 mm). Projete com folga, usando 0,25/0,25 mm.
- Cotação automática de hoje (5 PCBs, ENIG, 2 oz): placa nua US$ 152,39 em 4-5 dias. A montagem turnkey sai por US$ 148,59 para 50 itens únicos, 150 SMD e 12 PTH, com o stencil incluído. Os componentes são cobrados à parte, pelo preço de custo.
- Para o Brasil, o frete da placa nua (0,17 kg) ficou entre US$ 40 (FedEx) e US$ 60 (DHL). Com a placa montada vai ficar mais caro.
- A PCBWay não parece estar no Remessa Conforme. Então paga 60% de II sobre produto + frete, mais ICMS de 17% em SP calculado "por dentro", mais a taxa de serviço da DHL (US$ 22,50 ou 2%). Na prática, os impostos quase dobram o valor.
- Estimativa total para 5 placas montadas: cerca de US$ 1.200 entregues (US$ 611 de pedido + cerca de US$ 593 de impostos e taxas). O valor dos componentes é o que tem mais incerteza.
- Layout: laço quente mínimo, com o capacitor de entrada colado em VIN/PGND. Nó SW pequeno, plano de GND contínuo em L2, sense Kelvin e vias térmicas de 0,3 mm a cada 1,0-1,2 mm sob o QFN.
- EDA: KiCad 10.0.x com o plugin oficial da PCBWay, que exporta Gerber, BOM com MPN e arquivo de pick-and-place. Configure o DRC com as regras da PCBWay para 2 oz.

---

## 1. PCBWay capabilities relevant to this board

### 1.1 Fabrication (standard PCB line)

Source: PCBWay "PCB Capabilities", https://www.pcbway.com/capabilities.html (VERIFIED, 5 Dec 2026)

| Item | PCBWay rule | Use on this board |
|---|---|---|
| Layers | 1-14 layers on the standard line | 4 layers |
| Outer copper | 1 to 8 oz (35-280 µm) | **2 oz** (3 oz possible, but it widens the minimum spacing a lot, see below) |
| Inner copper | 1 / 1.5 / 2 / 3 / 4 oz, for 4-10 layer boards | 1 oz, or 2 oz for an inner GND/power plane |
| Thickness | 0.2-3.2 mm, 1.6 mm standard; ±10 % for t ≥ 1.0 mm | 1.6 mm |
| Min track/space (generic) | 0.1 mm / 4 mil | Do not use at 2 oz (see next table) |
| CNC drill | 0.15-6.0 mm. Holes under 0.2 mm or over 6 mm cost extra | Vias of 0.3 mm or larger |
| Annular ring | at least 0.15 mm (6 mil) | 0.15 mm or more; 0.2 mm on power vias |
| Finished hole tolerance | PTH ±0.08 mm, NPTH ±0.05 mm | Important for the VH and screw-terminal pins |
| Finishes | HASL (leaded or lead-free), immersion gold (ENIG), OSP, hard gold, immersion silver, immersion tin, ENEPIG | **ENIG** (flat pads for QFN/fine pitch) |
| Solder mask | green, red, yellow, blue, white, black, matte green/black, purple, none. No extra charge for green, red, yellow or blue | Green: cheapest, and it is the colour PCBWay rates as easiest for a fine mask bridge (see the advanced table) |
| Panelisation | V-score, tab-route, tab-route with stamp holes; keep 1.6 mm between boards when tab-routing | Not needed: at 127 x 76 mm the board is above PCBWay's 50 x 100 mm panelisation threshold (section 1.2) |
| Test | flying probe and AOI free | - |

Rules at heavier copper. Source: PCBWay "Advanced PCB Capabilities" table, which appears on the same page (https://www.pcbway.com/capabilities.html) (VERIFIED). All values are before compensation, given as normal / medium-difficulty process.

| Copper | Outer min width/space | Inner min width/space | Outer annular ring, via / component hole |
|---|---|---|---|
| 35 µm (1 oz) | 5/6 mil normal, 5/5 medium | 4/5 mil normal | 5 / 10 mil |
| 70 µm (2 oz) | **7/8 mil normal**, 6/7 medium | 6/8 mil normal | 7 / 12 mil |
| 105 µm (3 oz) | **10/12 mil normal**, 8/10 medium | 8/11 mil normal | 8 / 14 mil |

- On copper of 2 oz or more, the minimum solder-mask bridge is 5 mil (normal) or 4 mil (medium). Mask opening is 2 mil or more. Same advanced table (VERIFIED).
- **Implication for QFN:** with 2 oz outer copper, a 0.5 mm-pitch QFN has a gap between pads of about 0.2-0.25 mm, close to the 8 mil (0.2 mm) space rule. Pick parts with 0.5 mm pitch or wider. Check that the footprint's pad-to-pad gap is at least 0.2 mm. If a controller has 0.4 mm pitch, consider 1 oz outer copper with 2 oz inner planes instead (ESTIMATE, engineering judgement).
- Plugged vias: plug diameter 0.20-0.40 mm (70 % fill) on boards 0.4-2.4 mm thick (advanced table, VERIFIED).

### 1.2 Thermal vias in pads (via-in-pad)

- PCBWay describes via-in-pad as resin-filled with an electroplated cap (IPC-4761 Type VII). It says the process "requires more time and effort", which raises cost and lead time. Sources: https://www.pcbway.com/pcb_prototype/PCB_Via_in_Pad.html (VERIFIED) and https://www.pcbway.com/pcb_prototype/PCB_Via_Covering.html (VERIFIED: covers Types I-VII; Type VII is filled, planarised and plated over, and PCBWay uses epoxy resin as the filler).
- Their advanced quote page lists an option "All vias filled with resin and capped": https://www.pcbway.com/HighQualityOrderOnline.aspx (UNVERIFIED, search snippet only). **The price adder was not seen.** Get a quote with and without it.
- In a 2023 comment on the via-in-pad page, PCBWay staff called 0.15 mm vias "very expensive" and recommended 0.2 mm (VERIFIED, comment thread on the same page).
- **Recommendation for 2-5 boards:** use plain open thermal vias of 0.3 mm in the exposed pad. Shrink the paste on the EP to about 50-60 % with a windowed aperture to limit wicking. This avoids the filled-and-capped adder. Pay for filled and capped vias only if the converter datasheet requires it (ESTIMATE / design judgement).

### 1.3 Assembly (PCBA)

Sources: https://www.pcbway.com/assembly-capabilities.html (VERIFIED), https://www.pcbway.com/assembly-faq.html (VERIFIED), https://www.pcbway.com/pcb-assembly.html (VERIFIED)

- **Parts sourcing options:** consigned/kitted, turnkey, or partial turnkey (combo). For turnkey, PCBWay says it adds no markup on parts and asks for approval before any decision or substitution (assembly-capabilities, VERIFIED). It names authorised distributors including Digi-Key, Mouser, Arrow and Avnet (pcb-assembly.html, VERIFIED).
- **Process:** SMT, through-hole and mixed, on one or both sides. Leaded or lead-free solder. Laser-cut stainless stencil (VERIFIED).
- **Minimum order:** "as low as 5 pieces" (VERIFIED). The live order ticker on pcb-assembly.html also shows orders of 1-2 pieces, so 2-boards-only may be possible. Ask the sales rep (VERIFIED that the ticker shows them).
- **Fine pitch and BGA:** 01005 passives, BGA at 0.3 mm pitch with X-ray, 0.25 mm fine pitch (VERIFIED).
- **Board size:** 10 x 10 mm minimum, 250 x 500 mm maximum. Boards smaller than 50 x 100 mm, or non-rectangular boards, must be panelised (VERIFIED; the FAQ says 50 x 100 mm). This board is 127 x 76 mm, so no panel is needed.
- **Break-away rails:** needed if copper comes closer than 3.5 mm to the board edge (FAQ Q14, VERIFIED). Either keep 3.5 mm of edge clearance on the two long edges or let PCBWay add rails.
- **Inspection:** visual, AOI, X-ray "for BGAs, QFN", ICT, and functional test following your own procedure (VERIFIED). The functional-testing page says AOI is free, while X-ray and functional test cost extra: https://www.pcbway.com/pcb_prototype/PCB_Assembly_Functional_Testing.html (VERIFIED). **Request X-ray on the 10 A QFNs** to check voiding on the exposed pads.
- **Through-hole:** offered; the dedicated page is https://www.pcbway.com/pcb_prototype/Through_Hole_Assembly.html (not read). JST VH headers and screw terminals will be THT and counted as "thru-holes" in the quote (assembly-capabilities, VERIFIED).
- **Conformal coating:** a PCBWay Q&A says coating is available after assembly if you arrange it with your service rep: https://www.pcbway.com/project/question/Does_PCBWay_provide_conformal_coating_as_an_option_to_assembly_service.html (UNVERIFIED, snippet). No price seen.
- **Standards:** IPC-A-610 Class 2 (FAQ, VERIFIED); the PCBA landing page also mentions Class 3.
- **Turn time** starts only when all parts and files are complete (VERIFIED). For turnkey orders it depends on parts procurement; PCBs and the stencil are made while parts arrive (FAQ Q17, VERIFIED).
- **Leftover parts:** not returned unless you request it (FAQ Q6, VERIFIED). Ask for leftovers to be shipped back. Note that they add to the customs value.

### 1.4 Required files

Source: https://www.pcbway.com/assembly-file-requirements.html (VERIFIED)

- **Gerber RS-274X**, the same set as for fabrication. As a minimum, assembly needs copper, silkscreen and solder-paste layers.
- **BOM** in .xls, .xlsx or .csv. For turnkey, include: line #, quantity, reference designators, part number, description, package, type (SMT/THT/hybrid), **manufacturer name, manufacturer part number, distributor part number**. A sample BOM is linked on the page.
- **Centroid / pick-and-place:** reference, X, Y, rotation, side. SMT parts only. A sample file is linked on the page.
- Also recommended: assembly drawings, special instructions, photos.
- Drill: the fabrication page asks for Gerber (or .pcb/.pcbdoc). Excellon drill files are a standard part of a Gerber package (not explicitly read on a PCBWay page).

### 1.5 KiCad plugin and export

- Official plugin: https://github.com/pcbway/PCBWay-Plug-in-for-Kicad (VERIFIED, latest release v1.0.5, 31 Mar 2026). It exports Gerbers, an IPC netlist, a BOM and a pick-and-place file, and uploads them to PCBWay. The README says the plugin has been updated for KiCad 10 and can place assembly orders. Assembly ordering needs a "Manufacture Part Number" field, so run "Update Board from Schematic" first. BOM fields it needs: designator, quantity, MPN, package/footprint. Manufacturer and description are optional.
- Install it from KiCad's Plugin and Content Manager, or as a ZIP via "Install from File" (same page, VERIFIED).
- Manual position-file procedure in KiCad (set the drill/place origin, then File > Fabrication Outputs > Footprint Position File): https://www.pcbway.com/helpcenter/design_instruction/Generate_Position_File_in_Kicad.html (UNVERIFIED, snippet).

### 1.6 Design-rule files

- I found no official PCBWay `.kicad_dru` file in this search. Enter the rules by hand: see the table in section 4.2, taken from the capability tables above.

---

## 2. Cost and lead time (5 boards)

### 2.1 Bare PCB, from the PCBWay quote form

Source: https://www.pcbway.com/orderonline.aspx. QUOTE-BOT, 5 Dec 2026. Settings: 127 x 76 mm, qty 5, 4 layers, FR-4 TG150, 1.6 mm, inner 1 oz, green mask, white silkscreen.

| Variant | Price (USD) | Build time |
|---|---|---|
| ENIG, 2 oz outer | **152.39** | 4-5 days |
| same, faster | 203.77 / 252.78 / 465.78 | 72 h / 48 h / 24 h |
| HASL lead-free, 2 oz outer | 173.53 | 4-5 days |
| ENIG, 1 oz outer | 79.83 | 4-5 days |

- HASL quoted higher than ENIG. That is unusual and may reflect a promotion or a bot error, so re-check it manually.
- Going from 1 oz to 2 oz outer copper roughly doubles the bare-board price (QUOTE-BOT).
- For comparison, PCBWay's price page shows a 4-layer, 170 x 50 mm, 1 oz HASL board at "$173 → $115 / 10 pcs": https://www.pcbway.com/prototype_pcb/Price-of-PCB-Prototype.html (VERIFIED, customer example).

### 2.2 Assembly

- **QUOTE-BOT** on https://www.pcbway.com/quotesmt.aspx, 5 Dec 2026: turnkey, 5 boards, top side, 50 unique parts, 150 SMD, 0 BGA, 12 through-hole parts. Result: **US$ 148.59 ($29.70/board)**, 2-4 business days. No separate stencil, setup or DTP line was shown. Coating, X-ray and FCT had no listed price, so get those through the rep.
- PCBWay's landing page advertises "PCBA $29 / 20 pcs" and "PCBA provides free stencil" (https://www.pcbway.com/pcb-assembly.html, VERIFIED). Their FAQ says the online quote covers tooling, stencil and labour, and parts are added for turnkey (FAQ Q10, VERIFIED).
- **Components (ESTIMATE):** about US$ 40-70 per board for this BOM (10 A buck ICs or controllers with MOSFETs, shielded inductors, MLCC banks, eFuses, supervisors, JST VH, terminals). That makes **about US$ 250 for 5 boards including overage**. This is the largest uncertainty; replace it with PCBWay's BOM quote, which they say they provide within 24 h (pcb-assembly.html, VERIFIED).

### 2.3 Shipping to Brazil

- QUOTE-BOT, bare PCB at 0.17 kg: **FedEx-FICP US$ 40.32 (4-6 days), FedEx-IP US$ 51.09 (4-6 days), DHL US$ 60.31 (3-6 days)**. No registered-air or postal option was listed by the bot.
- With assembled boards and returned leftover parts, expect about 0.4-0.7 kg and about **US$ 55-80** (ESTIMATE).

### 2.4 Brazilian import (December 2026)

- **Regime:** courier (express) shipments with a customs value up to US$ 3,000 go through the **Regime de Tributação Simplificada (RTS)**, with **60 % Import Tax (II) on the customs value (goods + freight + insurance)**. Source: https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/topicos/tributacao (UNVERIFIED, snippet).
- **Remessa Conforme (PRC):** Receita Federal's page (updated 14 Sep 2026) gives these rates (VERIFIED):
  - certified sites: II 0 % up to US$ 50; above US$ 50, 60 % minus US$ 30;
  - **non-certified sites: 60 % with no discount.**
  - Source: https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/preciso-pagar-impostos-nas-compras-internacionais/quanto-pagarei-de-imposto
- Serasa reports that the 20 % "taxa das blusinhas" (the old rate up to US$ 50) was zeroed in May 2026 by MP 1.357/2026: https://www.serasa.com.br/blog/remessa-conforme/ (UNVERIFIED, snippet). This is irrelevant here because the order is far above US$ 50.
- **Assume PCBWay is NOT PRC-certified.** I did not check the RFB list. Check https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/empresas-certificadas-no-programa-remessa-conforme-prc. If it were certified, the saving would be only US$ 30.
- **ICMS:** charged "por dentro": base = (goods + freight + insurance + II) / (1 − rate). The rate is 17-20 % depending on the state (same RFB page, VERIFIED). The Comsefaz table lists **SP = 17 %**: https://comsefaz.org.br/novo/wp-content/uploads/2025/01/Aliquota-ICMS-import.-RTS-por-UF-17_-e-20_.pdf (UNVERIFIED, snippet). Ten states moved to 20 % in April 2025; SP was not among them: https://agenciabrasil.ebc.com.br/economia/noticia/2025-03/aliquota-do-icms-sobre-compras-internacionais-sobe-de-17-para-20 (VERIFIED in snippet text; article read via search result).
- **How the courier charges it:** DHL pays the taxes on arrival and bills the recipient through a Nota de Débito before delivery. DHL fees (VERIFIED, article dated 27 Nov 2026, https://www.dhl.com/discover/pt-br/taxes-and-customs/importacao-via-courier-rts):
  - administrative service: US$ 22.50 or 2 % of (II + ICMS), whichever is higher;
  - courier release fee: about US$ 4;
  - storage: US$ 0.40/kg/day if held;
  - physical inspection: US$ 10.
  - FedEx fees were not checked.

### 2.5 Landed-cost estimate (ESTIMATE, USD, SP, DHL)

| Line | USD |
|---|---|
| PCB 4L 2 oz ENIG (QUOTE-BOT) | 152.39 |
| Assembly labour + stencil (QUOTE-BOT) | 148.59 |
| Components (ESTIMATE) | 250.00 |
| Shipping (ESTIMATE, assembled) | 60.00 |
| **Customs value** | **610.98** |
| II 60 % (non-PRC) | 366.59 |
| ICMS 17 % por dentro | 200.22 |
| DHL admin (22.50) + release (~4) | 26.50 |
| **Total delivered** | **≈ 1,204** |

- Taxes and fees come to about 97 % of the customs value. Convert to BRL with the exchange rate on the day the declaration is registered (RFB page).
- Planning lead time: about 1-2 days of file review, plus 4-5 days of PCB work in parallel with parts procurement (roughly 3-10 days for turnkey), plus 2-4 days of assembly, 3-6 days in transit and 2-7 days in customs. That is **about 3-4 weeks** (ESTIMATE).
- **Cost levers:**
  - Use 1 oz outer with 2 oz inner planes if the thermal and current budget allows. This saved about US$ 72 on the bare board, before the 60 % + ICMS multiplier.
  - Leave THT connectors unpopulated and solder them locally, so their value is not taxed.
  - Order 5 boards rather than 2, since the setup cost is mostly fixed.

---

## 3. Layout checklist for the high-current bucks (TI / ADI derived)

Sources:
- ADI AN-136, "PCB Layout Considerations for Non-Isolated Switching Power Supplies" (H. Zhang): https://www.analog.com/en/resources/app-notes/an-136.html (VERIFIED via full search extract including its Table 1 checklist)
- TI SLYT614, "Five steps to a great PCB layout for a step-down converter" (C. Glaser): https://www.ti.com/lit/pdf/slyt614 (UNVERIFIED, conclusion list seen in extract)
- TI SLVA963, "Reduced Size, Double-Sided Layout for High-Current DC/DC Converters": https://www.ti.com/lit/pdf/slva963 (UNVERIFIED, snippet)
- TI SLMA002, PowerPAD application note: https://www.ti.com/lit/pdf/slma002 (UNVERIFIED, snippet: thermal vias of 0.3 mm)

**Stack-up (4 layers):** L1 power components and power routing (2 oz) / L2 solid GND / L3 VIN/VOUT pours and slow signals / L4 GND and signals (2 oz). A ground layer between the power and small-signal layers is AN-136 item 1.3 (VERIFIED).

| # | Check | Source |
|---|---|---|
| 1 | Place the input ceramic capacitor first, right at VIN/PGND. Minimise the CIN → high-side FET → low-side FET → PGND loop (the "hot loop"). TI says "every millimeter makes a difference". Use 0.1-10 µF X5R/X7R; avoid Y5V. | AN-136 (VERIFIED); SLVA963 (UNVERIFIED) |
| 2 | Keep the hot-loop components on one side and the power traces on one layer. If a layer change is unavoidable, make it in a continuous-current path (inductor output), using multiple vias. | AN-136 2.4 (VERIFIED) |
| 3 | Keep the SW node copper only as large as the current needs. Shield it with GND and keep it away from FB/sense. | AN-136 2.5 (VERIFIED) |
| 4 | Order of work: input cap → inductor and SW (with any snubber) → output cap and VOS → small-signal parts → single-point ground. | SLYT614 (UNVERIFIED) |
| 5 | Give each converter its own local input capacitor and a separate input current path, to avoid common-impedance coupling between unsynchronised supplies. Relevant here: 3.3 V, 5.3 V and 12/24 V share the input. | AN-136 2.7 (VERIFIED) |
| 6 | Put the analog/SGND island under the controller, with one SGND-PGND tie, ideally at the exposed pad. | AN-136 3.2-3.4 (VERIFIED) |
| 7 | Kelvin current sense: route SENSE+/− as a tight pair from the shunt pads, with the filter cap at the IC pins, away from SW/TG/BG/BOOST. Use the same rule for eFuse ILIM/IMON shunts. | AN-136 3.6 (VERIFIED) |
| 8 | Route FB/VOS from the output capacitor (or the load point) as a pair. Keep the FB divider next to the FB pin. | AN-136 3.7 (VERIFIED) |
| 9 | Route the TG/SW gate-drive pair with minimal loop area, on one layer. For controllers: INTVCC, PGND, TG, BG, SW and BOOST traces at least 20 mil wide. | AN-136 3.8, 3.10 (VERIFIED) |
| 10 | Exposed-pad thermal vias: 0.3 mm drill on a 1.0-1.2 mm pitch. For a 10 A QFN with a roughly 3 x 3 mm EP, that is a 3 x 3 grid (9 vias); for a larger EP, 12-16 vias. Connect them to the L2 GND plane and an L4 copper pour. Window the EP paste. | SLMA002 (UNVERIFIED); ADI LFCSP pitch summarised at https://www.ic-components.com/blog/Thermal-Vias-in-PCBs-Design-Guidelines,Thermal-Performance,and-Soldering-Considerations.jsp (UNVERIFIED); via count is an ESTIMATE |
| 11 | Use large VIN/VOUT/GND pours rather than traces. Use multiple vias for every layer change carrying power: about 1 A per 0.3 mm via is a common rule of thumb (ESTIMATE), so plan at least 10-12 vias per 10 A transition. | AN-136 2.2-2.3 (VERIFIED); via rating ESTIMATE |
| 12 | Place the output capacitors close to the load or connector. Keep VOUT copper from the inductor to the caps short and wide. | AN-136 1.1 (VERIFIED) |
| 13 | Spread the heat sources apart (the two 10 A stages). Do not stack them over each other on opposite sides. Keep sense resistors and electrolytics out of their heat. | judgement (ESTIMATE) |

**Copper width per amp (ESTIMATE, IPC-2221 external/internal curve fit, computed by me).** IPC-2152 generally allows narrower external traces than IPC-2221, so these figures are conservative. PCBWay's calculator: https://www.pcbway.com/pcb_prototype/trace-width-calculator.html (not read).

| Current | 2 oz outer, ΔT 10 °C | 2 oz outer, ΔT 20 °C | 1 oz inner, ΔT 20 °C |
|---|---|---|---|
| 3 A | 0.7 mm | 0.45 mm | 2.3 mm |
| 5 A | 1.4 mm | 0.9 mm | 4.7 mm |
| 10 A | **3.6 mm** | **2.4 mm** | 12.3 mm |

- Rule for this board: carry 10 A on 2 oz outer pours at least 4 mm wide, or on a pour plus a mirrored inner pour. Do not route 10 A on 1 oz inner copper alone.
- At the JST VH headers, the connector's own per-pin rating limits current before the copper does. Check the connector rating against the harness design (file 07).

---

## 4. EDA flow and pre-order review

### 4.1 Tooling

- **KiCad 10.0.x.** 10.0.0 was released in March 2026 (https://www.kicad.org/blog/2026/03/Version-10.0.0-Released/, UNVERIFIED snippet). 10.0.8 is listed in October 2026 (https://www.kicad.org/blog/2026/10/KiCad-10.0.8-Release/, UNVERIFIED snippet). Use the latest 10.0.x point release.
- Libraries: KiCad stock symbols and footprints for passives, JST VH (`Connector_JST:JST_VH_*`) and terminal blocks. For converter ICs, eFuses and inductors, use manufacturer models: TI and ADI "CAD/footprint" downloads (Ultra Librarian), SnapEDA or Component Search Engine. **Check every downloaded footprint against the datasheet land pattern**, especially EP size, paste windowing and pin 1 (ESTIMATE / practice).
- Add `MPN`, `Manufacturer` and `LCSC/Distributor PN` fields to every symbol. The PCBWay plugin needs the MPN field (section 1.5).
- Optional: use KiBot or KiCad's CLI jobsets for reproducible Gerber/drill/BOM/position output alongside the PCBWay plugin.

### 4.2 Suggested DRC values (derived from PCBWay tables, 2 oz outer / 1 oz inner)

| Rule | Set to | PCBWay basis |
|---|---|---|
| Min track (outer) | 0.20 mm | 7 mil normal at 70 µm |
| Min clearance (outer) | 0.25 mm (0.20 mm only in QFN fan-out) | 8 mil normal at 70 µm |
| Min track/clearance (inner, 1 oz) | 0.15 / 0.15 mm | 4/5 mil normal at 35 µm |
| Min drill (via) | 0.30 mm | under 0.2 mm costs extra; 0.15 mm is the minimum |
| Min annular ring | 0.18 mm (7 mil) outer at 2 oz | 7 mil at 70 µm |
| Via-to-via hole spacing | 0.30 mm or more | 11 mil or more for vias ≤ 0.45 mm |
| Copper to board edge | 0.5 mm (3.5 mm on long edges if no rails) | 0.25 mm minimum; 3.5 mm for SMT without rails |
| Solder-mask bridge | 0.13 mm (5 mil) | 5 mil at ≥ 2 oz |
| Silkscreen text | height ≥ 1.0 mm, line ≥ 0.15 mm | 0.8 mm / 0.15 mm minimum |

### 4.3 Review checklist before ordering

1. Run the schematic ERC clean. Every symbol has an MPN, every MPN is in stock, and no part is EOL. Mark DNP parts in both the BOM and the position file.
2. DRC is clean with section 4.2 rules. No unconnected items. Zone fills are refreshed.
3. Hot loops, SW nodes, Kelvin sense and FB routing match checklist section 3. Have a second person review against each converter's datasheet layout example.
4. EP thermal vias and paste windows are as specified. Decide between open vias and filled/capped vias (cost).
5. Current paths meet the width table. Via counts are adequate at every layer change.
6. Mechanical: hole sizes for VH and terminals match the datasheets within ±0.08 mm PTH tolerance. Mounting holes and keep-outs are placed. The board outline is on Edge.Cuts.
7. Assembly: the board is no longer an issue for panelisation. Long edges keep 3.5 mm clear, or rails are requested. Polarity and pin-1 marks are on the silkscreen. Fiducials (3 pieces, 1 mm) are added (ESTIMATE / practice).
8. Test points on every rail, PGOOD and EN, and on the eFuse fault lines. Write a short FCT/bring-up note to send to PCBWay if you buy functional test.
9. Outputs:
   - Gerber RS-274X plus Excellon, checked in KiCad's Gerber viewer;
   - BOM .xlsx with the PCBWay columns;
   - centroid in mm, with top/bottom side;
   - assembly drawing PDF. Optional: 3D render.
10. On the quote form, confirm:
    - 4 layers, 2/1 oz, ENIG, 1.6 mm, green mask;
    - X-ray for QFNs;
    - leftover parts returned;
    - lead-free solder;
    - approval required before any substitution.
11. Customs: make sure the commercial invoice shows the real value. Be ready to pay II + ICMS + DHL fees through the Nota de Débito.

---

## Source list

- https://www.pcbway.com/capabilities.html (VERIFIED)
- https://www.pcbway.com/assembly-capabilities.html (VERIFIED)
- https://www.pcbway.com/assembly-file-requirements.html (VERIFIED)
- https://www.pcbway.com/assembly-faq.html (VERIFIED)
- https://www.pcbway.com/pcb-assembly.html (VERIFIED)
- https://www.pcbway.com/pcb_prototype/PCB_Via_in_Pad.html (VERIFIED)
- https://www.pcbway.com/pcb_prototype/PCB_Via_Covering.html (VERIFIED)
- https://www.pcbway.com/pcb_prototype/PCB_Assembly_Functional_Testing.html (VERIFIED)
- https://www.pcbway.com/prototype_pcb/Price-of-PCB-Prototype.html (VERIFIED)
- https://www.pcbway.com/orderonline.aspx and https://www.pcbway.com/quotesmt.aspx (QUOTE-BOT, 5 Dec 2026)
- https://github.com/pcbway/PCBWay-Plug-in-for-Kicad (VERIFIED)
- Receita Federal "Quanto vou pagar de impostos?" (VERIFIED, updated 14 Sep 2026); RFB "Tributação" (UNVERIFIED)
- https://www.dhl.com/discover/pt-br/taxes-and-customs/importacao-via-courier-rts (VERIFIED)
- Comsefaz ICMS table PDF (UNVERIFIED); Agência Brasil, Mar 2025 (snippet); Serasa on MP 1.357/2026 (UNVERIFIED)
- ADI AN-136 (VERIFIED extract); TI SLYT614, SLVA963, SLMA002 (UNVERIFIED snippets)
- kicad.org release posts (UNVERIFIED snippets)
