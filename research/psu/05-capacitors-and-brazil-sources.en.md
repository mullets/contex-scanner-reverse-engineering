# 05 - Capacitor selection and Brazilian sources (Mean Well PPQ-1003D recap)

Versão em português (principal): [05-capacitors-and-brazil-sources.md](05-capacitors-and-brazil-sources.md)

Research date: 2026-12-05. Labels: **VERIFIED** = read on the fetched page; **UNVERIFIED** = search snippet only (page not opened, blocked, or the fetched page did not show the fact); **JUDGEMENT** = engineering reasoning of the author, not taken from a source.

## Resumo (pt-BR)

- As fotos permitem ler pouco: o capacitor principal é **Rubycon, 85 °C, 100 µF**, mas a tensão está escondida pela etiqueta "MODEL: PPQ-1003D"; os eletrolíticos pequenos do primário são 105 °C; os de saída estão ilegíveis (só o topo aparece). É preciso dessoldar/ler na bancada antes de comprar.
- Optoacopladores **U1 e U2** (DIP-4) e a referência **SHR1** (TO-92) existem na placa, mas a marcação não é legível nas fotos. U5 é um **LM358P**; o controlador é **FAN4803CP-2** (leitura clara).
- A folha de dados diz que os conectores são **JST VH (3,96 mm)**: CN1 = B3P-VH, carcaça VHR, terminal SVH-21T-P1.1. Não são Molex Mini-Fit Jr (o Mini-Fit fica no lado do equipamento, se existir).
- Regra de troca: mesma capacitância, tensão igual ou maior, 105 °C, série de baixa impedância com ESR e ripple iguais ou melhores, mesmo diâmetro e passo. Não usar polímero nas saídas sem medir a estabilidade.
- Dentro do Brasil, peças de marca com série declarada: **Mouser Brasil** (preço em USD, impostos cobrados na entrega) e **Ecotron (Santo André)**, que lista Rubycon ZLH em reais. Proesi, Baú da Eletrônica, Soldafria e Huinfinito vendem capacitor sem marca de primeira linha ou sem série declarada.
- Preços vistos em 05/12/2026: Rubycon 450TXW100 US$ 4,66 (Mouser); Rubycon 50ZLH470 R$ 48,30 (Ecotron); 100 µF/450 V "Huang" R$ 17,69 (Soldafria); 680 µF/16 V 105 °C R$ 2,25 (Proesi); LCR-T4 R$ 151,60 (Usinainfo).
- Não consegui confirmar em página aberta preço nacional de PC817 com faixa de CTR nem de TL431 em estoque; no Mouser há Sharp PC817X1/X2/X4 a US$ 0,69-0,83.
- Mercado Livre e Shopee anunciam "Rubycon ZLH", mas as páginas bloqueiam leitura automática e a autenticidade não pôde ser verificada.

---

## Part A - What can actually be read in the photos

Photos used (all of the same unit, board silkscreen `PPQ-1003-R4`, `2001-11-02`, date stamp `0309`):

- `/mnt/user-data/uploads/7b8ee6e0-image.png` (= `b8c71720-image.png`, thumbnail `/home/claude/agents/fonte/t_7b8ee6e0.jpg`) - primary side, oblique
- `/mnt/user-data/uploads/5d372f49-image.png` - close-up of the bulk capacitor and FAN4803
- `/mnt/user-data/uploads/a80da3a3-image.jpg` (= `ffb179d0`) - whole board from above
- `/mnt/user-data/uploads/eb455701-image.jpg` (= `ba75d96b`) - output end
- `/mnt/user-data/uploads/cf4e22b8-image.jpg` (= `ad16e932`), `dda84c05-image.jpg` (= `dd9762f9`), `f74454a2-image.jpg` (= `a25935f7`) - control area
- `/mnt/user-data/uploads/7920a25d-image.jpg` (= `2ac6c574`) and `/home/claude/agents/fonte/p1.jpg`, `p2.jpg`, `p3.jpg` - solder side (no component values)

All other files in both folders show the scanner logic boards, a FireWire card, DIP switches, labels or manual pages, not the supply.

Diameters are rough estimates scaled from the DIP-8 body in the same photo (error at least +/-2 mm; tall parts look bigger). Nothing below is guessed: where the print is not visible the cell says so.

### Electrolytic capacitors

| Position (silkscreen) | Value | Voltage | Temp. | Brand / series | Diameter (est.) | Reading |
|---|---|---|---|---|---|---|
| Bulk, beside PFC choke (silkscreen next to it looks like `C5`) | 100 µF (M) | hidden by the "MODEL: PPQ-1003D" label; only a trailing "V" shows | 85 °C | Rubycon; series letters cut off (only "E" of the line with 85 °C visible) | 22-25 mm | PARTIAL (brand, value, temperature CLEAR; voltage and series UNREADABLE) |
| `C9`, next to FAN4803 / D1 / R6 | not readable | not readable | "-40+105 °C" | not readable | about 5 mm | PARTIAL (temperature only) |
| Small can between FAN4803 and primary heatsink (silkscreen near it looks like `C14`) | print resembles "47 µF" but a leading digit/decimal may be hidden | not readable | "-40+105 °C" | not readable | about 6 mm | PARTIAL (do not order from this) |
| Small can near `ZD1` / `J22` | not readable (a "5" fragment only) | not readable | not readable | not readable | about 6 mm | UNREADABLE |
| Two small cans side by side near `C48`, beside SHR1 | not readable | not readable | not readable | not readable | about 5 mm each | UNREADABLE |
| Small black can near `C21` / `D7` | not readable | not readable | not readable | not readable | about 5 mm | UNREADABLE |
| Blue/violet-sleeved can beside it | not readable | not readable | not readable | not readable (different sleeve colour from the others) | 8-10 mm | UNREADABLE |
| Small grey can between bulk capacitor and PFC choke | not readable | not readable | not readable | not readable | about 5 mm | UNREADABLE |
| Five cans at the output edge (behind the output headers and between the two toroids) | not readable (tops only; fragments "25", "4°") | not readable | not readable | black sleeve, K-shaped vent | 8-10 mm each | UNREADABLE |
| One can at the corner near `SVR1` / `R87` | not readable | not readable | not readable | black sleeve | about 10 mm | UNREADABLE |
| One small can near `LED1` | not readable | not readable | not readable | not readable | about 5 mm | UNREADABLE |

Count: about 15 electrolytics are visible from above; confirm on the bench because parts may hide behind the heatsinks.

### Optocouplers, reference, ICs, trim-pots, connectors

| Item | Position | What is readable | Reading |
|---|---|---|---|
| Optocoupler | `U1` | 4-pin DIP, dark body; top marking not legible | UNREADABLE (position CLEAR) |
| Optocoupler | `U2` | 4-pin DIP, same body as U1; top marking not legible | UNREADABLE (position CLEAR) |
| Shunt reference | `SHR1` (TO-92, near `C41`/`R58`) | silkscreen `SHR1` legible; flat face of the part not visible | PARTIAL (position only; type not read) |
| TO-92 parts | near `D21`/`D22`, and near `R37`/`R43` | no marking visible; function unknown (could be transistor or reference) | UNREADABLE |
| Op-amp | `U5` | "LM358P" (date/lot line above it partly legible) | CLEAR |
| PFC/PWM controller | 8-pin DIP near `C15`/`C16`/`C17` | Fairchild logo, "B26AD", "FAN4803", "CP2" | CLEAR |
| TO-126/TO-220 part | `SCR1` | silkscreen `SCR1` legible; body print only fragments ("W 31") | PARTIAL |
| Trim-pot | `SVR1` (corner near `ZD10`/`ZD12`, `LED1`) | white single-turn top-adjust; value not visible | PARTIAL (position only) |
| Trim-pot | second one near `R83`/`R78` | same type; its silkscreen is not legible (presumably SVR2) | PARTIAL |
| AC connector | `CN1` | silkscreen "CN1", "AC/N", "AC/L"; white 3-position header with centre pin absent | CLEAR |
| DC connectors | output edge | two white shrouded headers side by side (about 8 + 5 pins); designators not legible | PARTIAL |
| Fuse | near CN1 | "F 4A/250V" printed on board | PARTIAL |
| Film capacitors | near FAN4803 | "223J 100V" (green), ".15 J 100" (box) | CLEAR |
| X capacitor | input filter | "MKP X2", value line cut off | PARTIAL |
| Other labels | - | transformer label "CA330?E902" (overwritten in pen); PFC choke "12280V"; PCB "94V0"; hand-written sticker "CI 8 pinos DIP FAN4803" | PARTIAL |

Datasheet cross-check for the connectors (VERIFIED, https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf): CN1 is JST B3P-VH or equivalent (pin 1 AC/L, pin 2 no pin, pin 3 AC/N); the DC side is a 5-pin group (pins 1-3 V2, pin 4 V3, pin 5 V4) and an 8-pin group (pins 1-3 V1, pins 4-8 COM); mating housing JST VHR, terminal JST SVH-21T-P1.1. This matches the photos (3-position header with the middle pin missing; 8 + 5 pins). **So the supply uses JST VH, 3.96 mm pitch, not Molex Mini-Fit Jr.** A Mini-Fit Jr style white 2x4 plug is visible on the scanner logic board (`/home/claude/agents/fonte/j18a.jpg`, position `J18`), which is the other end of the harness.

### What to do before ordering

1. Peel or lift the model label on the bulk capacitor to read its voltage and series; measure can diameter, height and lead pitch.
2. Read every output capacitor from the side (value, voltage, series, size) and note which rail each sits on.
3. Read U1/U2 (maker, type, CTR rank letter) and SHR1 under a loupe.

---

## Part B - Recapping guidance for a PFC + PWM supply

Facts about this supply that drive the choice (VERIFIED, same datasheet URL as above): PFC stage at 67 kHz and PWM stage at 134 kHz; ripple and noise limit 100 mVp-p on 3.3 V and 5 V, 150 mVp-p on 12 V and 24 V; hold-up 18 ms at full load; working ambient -10 to +60 °C with convection load derating to 50 % at 60 °C; overall size 177.8 x 107.95 x 40 mm, so capacitor height is tightly limited.

### General rules

- Match capacitance, voltage rating, ESR, temperature/endurance and physical size, not only capacitance and voltage; test under load afterwards. VERIFIED (summary of fetched page), https://www.coreviacap.com/posts/atx-power-supply-recap-match-output-capacitor-esr
- A Brazilian distributor's own product page gives the same rule for switching supplies: keep the low-ESR series and 105 °C where the original had them; a higher voltage rating is acceptable if capacitance and fit are kept, a lower one is not. VERIFIED, https://www.ecotroncomponentes.com.br/componentes-eletronicos/capacitores/capacitor-eletrolitico-470uf-50v-radial-12-5x20mm-105-c-50zlh470mefc12-5x20-rubycon
- Electrolytics are the dominant failure item in switchers. VERIFIED (summary), https://audioxpress.com/article/repairing-switching-mode-power-supplies . Parts sitting next to hot components age fastest. UNVERIFIED (snippet), https://www.eevblog.com/forum/repair/why-smps-takes-20-minutes-to-power-up/
- Test before blanket replacement is a defensible alternative; some decades-old parts still measure fine. VERIFIED (summary), https://www.eevblog.com/forum/repair/power-supply-recap-electrolytics-vs-polymer/ . JUDGEMENT: with a 2003 date code and an 85 °C bulk part, a full recap as planned is reasonable.

### (1) Bulk capacitor on the PFC bus

- JUDGEMENT: a boost PFC bus normally sits near 380-400 V, so the original is 400 V or 450 V; this must be read, not assumed. Fit 450 V if the diameter and height allow it, and move from 85 °C to 105 °C.
- Real candidates in stock (VERIFIED on Mouser Brasil listing, 2026-12-05, https://br.mouser.com/c/passive-components/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-leaded/?capacitance=100%20uF&voltage%20rating%20dc=450%20VDC&maximum%20operating%20temperature=%2B%20105%20C ), all 100 µF 450 V 105 °C, 7.5 mm pitch:

| Part | Size | Life | Ripple | Price (qty 1) | Stock |
|---|---|---|---|---|---|
| Rubycon 450TXW100MEFR18X35 (TXW) | 18 x 35 mm | 12,000 h | 740 mA | US$ 4.66 | 1,809 |
| Rubycon 450QXW100MEFR16X35 (QXW) | 16 x 35 mm | 2,000 h | 730 mA | US$ 4.83 | 161 |
| Nichicon UTF2W101MND (UTF) | 18 x 31.5 mm | 5,000 h | 1.16 A | US$ 4.88 | 569 |
| Chemi-Con EKXJ451ELL101ML50S (KXJ) | 16 x 50 mm | 12,000 h | 855 mA | US$ 6.34 | 398 |
| KEMET ESU107M450AN9AA (ESU) | 18 x 50 mm | 12,000 h | 1.56 A | US$ 4.83 | 2,798 |

- JUDGEMENT: the photo suggests the original can is wider than 18 mm (22-25 mm, possibly snap-in or 10 mm pitch). An 18 mm part with 7.5 mm pitch will only fit if the board has the alternative holes; measure the pitch first. The 40 mm overall height of the supply rules out the 50 mm long parts unless mounted lying down. In a PFC stage the bulk capacitor carries both 100/120 Hz and switching-frequency ripple, so prefer the higher ripple rating at equal size.

### (2) Low-voltage output filters

- The requested families are all long-life, low-impedance 105 °C types: Rubycon ZLH/ZLJ/YXF/YXJ, Nichicon PW/HE/PM/UHW, Panasonic FR/FM/FC/FS, Chemi-Con KY/KZE/KZH. JUDGEMENT: for a 2001 design the nearest equivalents in ESR terms are the "low impedance" classes (Rubycon ZLH/YXJ, Nichicon PW/HE, Panasonic FR/FM/FC, Chemi-Con KY/KZE), not the ultra-low-ESR motherboard classes (KZG, Rubycon MCZ, Nichicon HN/HZ) and not polymers.
- Example of the data to compare: Rubycon 50ZLH470MEFC12.5X20 is listed with ESR 27 mOhm, ripple 2.05 A, 10,000 h, 12.5 x 20 mm, 5 mm pitch. VERIFIED, Ecotron URL above.
- Rubycon ZLH is stocked at Mouser Brasil, e.g. 35ZLH470MEFC10X16 at US$ 0.82 (12,723 in stock), 35ZLH2200MEFC16X25 at US$ 2.34, 50ZLH100MEFC8X11.5 at US$ 0.48. VERIFIED 2026-12-05, https://br.mouser.com/pt/c/passive-components/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-leaded/?m=Rubycon&series=ZLH
- Matching rules (JUDGEMENT):
  - ESR/impedance at 100 kHz: equal to the original series or lower by up to roughly a factor of two; avoid going an order of magnitude lower.
  - Ripple current at 100 kHz and 105 °C: equal or higher than the original part, per can. With 134 kHz switching the 100 kHz rating applies directly.
  - Voltage: same or one step higher (e.g. 6.3 V to 10 V on 3.3 V, 10 V to 16 V on 5 V, 16 V to 25 V on 12 V, 35 V to 50 V on 24 V). Much higher voltage in the same can size usually means higher ESR and lower ripple rating, so check the table rather than assuming "more volts is better".
  - Size: same diameter and lead pitch (5 mm pitch for 10-12.5 mm cans, 3.5 mm for 8 mm, 2/2.5 mm for 5-6.3 mm); height must clear the 40 mm envelope and the heatsink fins.
  - Parallel groups on one rail: replace all cans of the group with the same part number so ripple current shares evenly.
- Other brands named in the brief (Samwha, Elite, CapXon) were not found with a declared series at any Brazilian shop checked; treat generic "low ESR 105 °C" parts as unknown ESR until measured.

### (3) Controller VCC and start-up capacitors

- Typical symptom of a worn small primary electrolytic: the supply starts without load but not with load, or fails to start; the part is usually a very small 25-50 V capacitor close to the PWM chip. UNVERIFIED (search excerpt of the article, not present in the fetched summary), https://audioxpress.com/article/repairing-switching-mode-power-supplies
- The mains bulk capacitor is seldom the failed part according to the same article. UNVERIFIED (search excerpt), same URL.
- JUDGEMENT on why they go first: they are small (little electrolyte to lose), sit beside the controller, start-up resistors and heatsink, and carry the gate-drive pulse current of the IC. Their ESR rise starves the controller during start-up, giving hiccup or slow start.
- JUDGEMENT on the replacement: use a 105 °C long-life low-impedance part of the same value (Rubycon YXJ/ZLH, Nichicon PW/HE, Panasonic FR/FC, Chemi-Con KY) with a voltage rating at or above the original, and add a 100 nF film or X7R ceramic directly across the IC supply pins if none is fitted; the small parallel capacitor carries the fast current edges and keeps working when the electrolytic ages. Do not increase the VCC capacitance much: start-up time and hiccup timing depend on it. On this board C9 and the neighbouring 105 °C cans around the FAN4803 are the parts in question (values not yet read).

### Polymer capacitors and loop stability

- Older switchers may depend on the output capacitor ESR for loop stability, and polymer replacements can introduce oscillation where the design did not allow for them. VERIFIED (summary), https://www.eevblog.com/forum/repair/power-supply-recap-electrolytics-vs-polymer/
- A capacitor maker's repair note gives the same advice: no solid-polymer substitution unless the ESR specification matches. VERIFIED (summary), https://www.coreviacap.com/posts/atx-power-supply-recap-match-output-capacitor-esr
- TDK's replacement guide warns that very low ESR can leave phase compensation insufficient and cause abnormal oscillation in converters designed around aluminium electrolytics. UNVERIFIED (search excerpt), https://product.tdk.com/en/techlibrary/solutionguide/mlcc_replace-guide.html
- Würth application note ANP117 covers the effect of the output capacitor on the feedback loop. UNVERIFIED (title only), https://www.we-online.com/components/media/o799539v410%20ANP117a_EN.pdf
- JUDGEMENT: this supply regulates through a TL431-type reference and optocoupler with a fixed compensation network; the ESR zero of the output electrolytics is part of that loop. Stay with wet aluminium low-impedance types on the outputs. If polymers are ever tried, check the step-load response on a scope before use.

### Counterfeits

- Fakes commonly carry false ratings (overstated capacitance, wrong temperature class) and copy Chemi-Con, Nichicon and Rubycon with small visual differences; they are mostly met in goods bought from marketplaces or directly from China. VERIFIED (summary), https://www.badcaps.net/forum/general-topics/general-capacitor-questions-issues/27900-fake-counterfeit-capacitors
- A case size that does not exist in the maker's datasheet for that part number is a warning sign, and the thread's advice is to buy from authorised vendors. VERIFIED (summary), https://www.eevblog.com/forum/chat/rubycon-bxc-series-from-regional-distributor-genuine-or-fake/
- Further cues from forum snippets: fake Rubycons may show the right vent but a wrong bottom seal or slightly altered print; print that wipes off with alcohol and loose sleeves are common. UNVERIFIED (snippets), badcaps URL above and https://www.diyaudio.com/community/threads/how-can-i-spot-a-fake-nichicon-capacitor.264759/
- Practical checks (JUDGEMENT): compare diameter x length and lead pitch with the datasheet table for that exact value; check the series code and lot code are printed; weigh against a known-good part; measure capacitance and ESR at 100 kHz against the datasheet limit; distrust any listing that names a brand but no series and no full part number.

---

## Part C - Where to buy in Brazil (prices seen 2026-12-05)

No currency conversion is given; USD prices are before freight and Brazilian import charges.

### Catalogue distributors

| Source | Genuine branded low-ESR series? | How it reaches Brazil | Status |
|---|---|---|---|
| **Mouser Brasil** https://br.mouser.com | Yes: Rubycon ZLH/TXW/QXW, Nichicon UTF, Chemi-Con KXJ/KXN, KEMET, Sharp PC817X listed with stock | Prices in USD, terms FCA shipping point; import taxes, customs fees and contributions are collected at delivery; no minimum order value; local office in Florianópolis (0800-892-2210) | VERIFIED, https://br.mouser.com/pt/customer-resource-center/ and https://br.mouser.com/pt/new-customers/ |
| Mouser freight | Flat US$ 35 via FedEx/DHL/UPS anywhere in Brazil | - | UNVERIFIED (snippet; the fetched page did not show it), https://br.mouser.com/pt/localoffice-br/ |
| **DigiKey** https://www.digikey.com.br | Authorised distributor (stock not checked in this session) | Prepaid UPS/FedEx/DHL freight ships CPT: customs duties and taxes are the buyer's responsibility; the page shows no DDP option for Brazil | VERIFIED, https://www.digikey.com.br/pt/help-support/delivery-information/incoterms |
| **Newark (Farnell group)** https://www.newark.com/pt-BR/brasil | Authorised; Panasonic FR parts have pt-BR pages (e.g. EEU-FR1H4R7, UNVERIFIED snippet https://www.newark.com/pt-BR/panasonic/eeu-fr1h4r7/aluminium-electrolytic-capacitor/dp/46W1692 ) | Individuals buy on the site (limit US$ 3,000); DHL flat US$ 40; site does not compute tax; page states import duty 60 % of goods plus freight and ICMS about 18 %, collected by the carrier; CPF needed on the address; companies go through the representative LATeRe | VERIFIED, https://www.newark.com/pt-BR/brasil |
| RS | Not checked: no Brazilian storefront was found in this session | - | not researched |

JUDGEMENT: Mouser, DigiKey and Newark ship from abroad, so they satisfy "buy inside Brazil" only in the sense of a Brazilian storefront with door delivery and tax collected by the courier. The tax percentages above are Newark's own statement, not checked against current customs rules. For a handful of capacitors the fixed freight dominates the cost, so one consolidated order (capacitors, optocouplers, TL431, JST VH parts) is the sensible approach.

### Domestic shops

| Shop | What was seen | Brand declared? | Status |
|---|---|---|---|
| **Ecotron Componentes** (Santo André, SP) | Rubycon 50ZLH470MEFC12.5X20, 470 µF 50 V, R$ 48,30, 89 available; page claims original product from authorised distributor, with invoice | Yes, full Rubycon part number and ZLH data | VERIFIED, https://www.ecotroncomponentes.com.br/componentes-eletronicos/capacitores/capacitor-eletrolitico-470uf-50v-radial-12-5x20mm-105-c-50zlh470mefc12-5x20-rubycon |
| Ecotron, bulk alternative | Epcos B43845-A9227-M snap-in 220 µF 400 V 26 x 40 mm, R$ 13,90 (shown as related product) | Yes (Epcos) | VERIFIED on the same page; wrong value and size for this board, listed only as evidence of stock type |
| **Soldafria** | 100 µF x 450 V, 22 x 40 mm, R$ 17,69, stock 15, brand "Huang"; no temperature, series or ripple data | Generic brand | VERIFIED, https://www.soldafria.com.br/capacitor-eletrolitico-100uf-x-450v |
| **Proesi** | "Low ESR" 680 µF / 16 V 105 °C radial, R$ 2,25, 291 in stock; no maker or series stated | No | VERIFIED, https://www.proesi.com.br/capacitor-eletrolitico-low-esr-680uf-16v-radial-105-c |
| **Baú da Eletrônica** | 470 µF / 25 V (105 °C in URL), R$ 0,55 (R$ 0,50 Pix), brand field "Importado" | No | VERIFIED, https://www.baudaeletronica.com.br/produto/capacitor-eletrolitico-470uf-25v-105c.html |
| **Huinfinito** | Category lists name, value and price only (e.g. 47 µF/400 V R$ 3,68; 680 µF/400 V R$ 44,99); no 100 µF 400/450 V on the first page | No | VERIFIED, https://www.huinfinito.com.br/13-capacitor-eletrolitico |
| Achei Componentes | Kit of 500 Rubycon 25ZLH150MEFC 150 µF 25 V 6 x 11 mm, R$ 160,00 | Claims Rubycon ZLH | UNVERIFIED (snippet), https://www.acheicomponentes.com.br/capacitores/kit-500-pecas-capacitor-eletrolitico-150uf-150mf-25v-105-c-6x11mm-25zlh150mefc-rubycon |
| Power Circuit | "Low ESR" 100 µF/25 V 5 x 11 mm 105 °C, box of 2000 R$ 313,60, brand code JWCO | Generic | UNVERIFIED (snippet), https://www.powercircuit.com.br/capacitor-eletrolitico-low-esr-100uf-25v-5x11mm-105c-p254mm-fitado-jwco |
| Mercado Livre | Listing "30x 680 µF/25 V 105 °C 10x16 mm Rubycon ... ZLH", about R$ 45; listing "10x 1000 µF 6.3 V 8x12 NCC KZG" | Claims only; page blocked to automated reading, authenticity not checkable | UNVERIFIED (snippets), https://www.mercadolivre.com.br/30x-capacitor-eletrolitico-680uf25v-105-10x16mm-rubycon/up/MLBU3291709137 and https://www.mercadolivre.com.br/10x-capacitor-eletrolitico-1000uf-63v-8x12mm-ncc-kzg/up/MLBU5306294627 |
| Mult Comercial, Eletrogate, Curto Circuito, Santa Ifigênia shops | Site-restricted searches returned no capacitor listings with declared brand/series | - | not confirmed either way |

Conclusion for capacitors: only Mouser Brasil (and by status DigiKey/Newark) and Ecotron were seen offering parts with a full manufacturer part number. Every general hobby shop checked sells unbranded or house-brand parts with no ESR or ripple data; those are acceptable for nothing on this board except, at most, non-critical positions after measurement. Marketplace "Rubycon/NCC" kits carry the counterfeit risk described in Part B (note that KZG is an ultra-low-ESR motherboard series and is not a suitable choice here anyway).

### Optocouplers (PC817 class)

- Mouser Brasil lists Sharp PC817X with CTR-rank part numbers in stock: PC817X1NIP1B US$ 0.69 (337), PC817X2NIP1B US$ 0.73 (461), PC817X4NIP1B US$ 0.83 (5,822), PC817XNNIP1B US$ 0.72 (794). The listing page did not show package or CTR range, so check the datasheet suffix table before ordering (through-hole DIP-4 is needed). VERIFIED 2026-12-05, https://br.mouser.com/c/?q=PC817X
- Domestic: Soldafria's search for "pc817" reports 5 items (3 in stock), but names and prices were not readable. VERIFIED count only, https://www.soldafria.com.br/index.php?route=product/search&search=pc817
- Achei Componentes "kit 10 PC817 DIP-4 Sharp" R$ 15,20; Shopee "PC817/EL817 Sharp" R$ 25,90; Comp do Som PC817/EL817 SMD from R$ 1,83. UNVERIFIED (snippets; none states a CTR rank), e.g. https://www.compdosom.com.br/pc817-el817-el817a-smd-optoacoplador-original/
- JUDGEMENT: fit the same CTR rank letter as the original once U1/U2 are read; a different rank changes loop gain. No domestic listing with a stated rank was found.

### TL431

- Baú da Eletrônica has a TL431 page (brand "Importado") but it is out of stock and shows no price. VERIFIED, https://www.baudaeletronica.com.br/produto/regulador-de-tensao-ajustavel-tl431.html
- No other domestic TL431 price was confirmed. JUDGEMENT: order a TI/onsemi/ST TL431 in TO-92 with the same grade and pinout as SHR1 in the same Mouser/DigiKey order; confirm first that SHR1 really is a TL431 (it has not been read).

### Connectors

- Needed for the supply itself: JST VH (3.96 mm) housings VHR-3N, VHR-5N, VHR-8N class and SVH-21T-P1.1 terminals, per the datasheet (VERIFIED, datasheet URL in Part A). No Brazilian shop listing for genuine JST VH was confirmed; marketplace "JST VH 3.96 mm" kits appear in snippets only. Soldafria's menu shows Molex KK-type (5045/5051) items, which are a different family. VERIFIED (menu only), https://www.soldafria.com.br/index.php?route=product/search&search=conector%20VH%203.96
- Mini-Fit Jr (4.2 mm) for the equipment side: Eletrodex lists a female terminal "5556T" for Mini-Fit 4.2 mm at R$ 0,25 (8,313 in stock), a male terminal at R$ 0,30 and female housings MFAM-02 to MFAM-20 from R$ 0,65; no manufacturer is named, so treat them as compatibles. VERIFIED, https://www.eletrodex.net/terminais/terminal-femea-5556t-para-conector-mini-fit-4-2mm . Genuine Molex 5557/5556 are carried by Mouser (UNVERIFIED snippet).

### ESR meter

- Usinainfo: LCR-T4 component tester with case, R$ 151,60 Pix (R$ 159,58 card), last 2 units; page gives no ESR range and does not mention in-circuit use. VERIFIED, https://www.usinainfo.com.br/testadores-e-medidores-diversos/medidor-de-esr-testador-universal-de-componentes-eletronicos-lcr-t4-case-e-manual-5185.html
- Eletrogate: LCR-T4 module, out of stock, no price shown. VERIFIED, https://www.eletrogate.com/modulo-testador-de-componentes-medidor-esr-lcr-t4
- MESR-100 in-circuit ESR meters are sold on Mercado Livre. UNVERIFIED (snippet, no price read), https://lista.mercadolivre.com.br/mesr-100-medidor-de-esr
- JUDGEMENT: the LCR-T4 class reads ESR out of circuit at low frequency and is enough to sort good from bad; a 100 kHz meter such as the MESR-100 is the better tool for comparing against datasheet impedance figures.

---

## Gaps and cautions

- Output capacitor values, the bulk capacitor voltage, the optocoupler type and the reference type are **not** known from the photos. No shopping list can be final until they are read on the bench.
- Part B source pages were mostly read through automatic page summaries; the detailed series recommendations are the author's judgement and are marked as such.
- Not researched or not confirmed: RS, Mult Comercial, Curto Circuito, Santa Ifigênia stores, DigiKey stock and prices, domestic prices for TL431 and rank-marked PC817, a Brazilian source for genuine JST VH parts.
- Method: 25 web searches completed (one further search failed), about 30 pages fetched.
