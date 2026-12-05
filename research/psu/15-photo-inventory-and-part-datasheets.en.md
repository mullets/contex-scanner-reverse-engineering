# 15 - Photo inventory of the PPQ-1003D and datasheet facts for the parts identified

Versão em português (principal): [15-photo-inventory-and-part-datasheets.md](15-photo-inventory-and-part-datasheets.md)

Research date: 2026-12-05. Scope: (A) what can really be read in the local photos of our unit; (B) datasheet facts for the parts identified, plus capacitor-brand history.

Labels: **VERIFIED** = clearly read in the photo named / read on the fetched page; **PARTIAL** = part of the marking read, rest hidden or blurred; **UNVERIFIED** = search hit or title only, page not read; **INFERENCE** = my reasoning, not a reading and not a source statement. Reading confidence in the tables: CLEAR / PARTIAL / GUESS / UNREADABLE.

## Resumo (pt-BR)

- Abri todas as imagens das duas pastas. Só 7 fotos distintas mostram a fonte (mais 3 recortes do lado da solda e 1 figura do manual); o resto é placa lógica, FireWire, painel, etiquetas e DIP switches.
- Leituras seguras: controlador **FAN4803 CP2** (Fairchild, lote B26AD), **U5 = LM358P** (Texas), capacitor principal **Rubycon 85 °C 100 µF** (tensão escondida pela etiqueta), placa **PPQ-1003-R4 / 2001-11-02 / carimbo 0309**, filmes "223J 100V" e ".15J100", capacitor X2 MKP.
- Leituras parciais: **SCR1** parece **BT169D** (lê-se "?T169D / W 31"); um eletrolítico pequeno perto de ZD1 marca **"47 µF, -40+105 °C"** (pode haver vírgula escondida: não comprar por esta leitura); C9 só mostra "105 °C".
- Ilegíveis nas fotos atuais: **U1/U2 (optoacopladores), SHR1 (referência), todos os capacitores de saída, todos os zeners, RTH1, os semicondutores dos dissipadores e o valor dos trimpots**.
- **A fonte já foi reparada antes**: há etiqueta de oficina ("LIGA FONTE") no lado da solda, etiqueta manuscrita "CI 8 pinos DIP FAN4803" no dissipador e várias soldas refeitas à mão com fluxo queimado, inclusive nos 8 pinos de um CI DIP (provavelmente o FAN4803) e em vários componentes de dois terminais. Um capacitor de capa azul/violeta destoa dos demais.
- Layout: U1 e U2 ficam sobre um rasgo de isolação entre os dois dissipadores; U5 (LM358P) e SHR1 estão do lado secundário; SCR1 está do lado primário, colado ao FAN4803 (coerente com trava de sobretensão, inferência).
- Pesquisa: PC123 é do tipo "isolação reforçada" e as faixas de ganho são diferentes das do PC817 (L/M/N/E contra A/B/C/D); EL817 e LTV-817 têm Vceo de 35 V contra 80 V dos Sharp; TL431 (2,495 V, até 36 V) e TLV431 (1,24 V, até 6 V) não são trocáveis e a marcação no corpo os distingue.
- Marcas de capacitor: não achei declaração oficial da Mean Well; relatos de fórum mostram CapXon, Jamicon, Samxon, Elite e Rubycon em fontes Mean Well. Na nossa, o único fabricante lido é Rubycon (no capacitor principal). A "praga dos capacitores" (1999-2007) atingiu sobretudo marcas taiwanesas de baixa impedância.
- No fim há a lista exata de fotos que faltam para fechar a lista de peças.

---

## Part A - Photo inventory

### A.0 Which files show the power supply

All `.jpg`/`.png` files in `/home/claude/agents/fonte/` and `/mnt/user-data/uploads/` were opened (contact sheets of every unique file, then full-resolution crops of the PSU photos). The `t_*.jpg` files in `agents/fonte/` are reduced copies of the uploads with the same hash-style name; `s1.jpg`/`s2.jpg` are contact sheets. Twelve uploads are byte-identical duplicates (listed in brackets).

| PSU photo (short name used below) | File | View |
|---|---|---|
| **TOP** | `/mnt/user-data/uploads/a80da3a3-image.jpg` (= `ffb179d0`) | Whole board from above, component side |
| **OUT** | `/mnt/user-data/uploads/ba75d96b-image.jpg` (= `eb455701`) | Output end and main transformer |
| **CTRL-1** | `/mnt/user-data/uploads/dd9762f9-image.jpg` (= `dda84c05`) | Optocouplers, U5, SHR1 (best view of the feedback area) |
| **CTRL-2** | `/mnt/user-data/uploads/ad16e932-image.jpg` (= `cf4e22b8`) | Secondary heatsink, U5, optocouplers, part of primary |
| **CTRL-3** | `/mnt/user-data/uploads/a25935f7-image.jpg` (= `f74454a2`) | Oblique: U5 marking, FAN4803, C9, ZD1 area |
| **PRI** | `/mnt/user-data/uploads/7b8ee6e0-image.png` (= `b8c71720`) | Low oblique of the primary control corner (best single photo) |
| **BULK** | `/mnt/user-data/uploads/5d372f49-image.png` | Close-up of bulk capacitor label and FAN4803 |
| **SOLDER** | `/mnt/user-data/uploads/2ac6c574-image.jpg` (= `7920a25d`); details `/home/claude/agents/fonte/p1.jpg`, `p2.jpg`, `p3.jpg` | Solder side |
| Manual figure | `/home/claude/agents/fonte/m33-033.png` | Service-manual "Fig. 3-1 SMPS Test Points" (drawing, not our unit) |

Not the PSU (ignored): scanner controller board and details (`02605ca3`, `16a938d3`, `1c0c6a94`, `208ae351`, `62291901`, `96eeb895`, `bb06deb4`, `c7c55faf`, `fd.jpg`, `j18a.jpg`, `z1`-`z5.jpg`), FireWire/camera boards with TSB43AA82 (`1b4a6492`, `1d4418a4`, `202a77bd`, `211a1315`, `28d25479`, `2b6ba571`, `2bd2c900`, `355d88bb`, `4b420978`, `4bec4970`, `4e5cc18a`, `4f1e8982`, `52d08118`, `71c42430`, `7fffbc2f`, `b31fe7e5`, `c625fa1c`, `da84baaf`, `df2022d7`, `ef921fba`, `ff2666d9`), PC FireWire card (`38ebe2c9`), operator panel (`61180cb8`), DIP switches (`a1c28908`, `aabdc2b4`), nameplate (`a37fc864`), scanner interior (`eaca760d`), voltage table screenshot (`23c25509`), manual pages (`m24`, `m49`, `m50`).

Working crops are in `/home/claude/agents/fonte/crops/` (41 files). The six most useful were copied to `/home/claude/repo/hardware/photos/psu-crops/`:

| File | Shows |
|---|---|
| `primary-controller-area_FAN4803_SCR1_C9_ZD8_RTH1_bulk-cap.jpg` | From PRI: FAN4803, SCR1 marking, C9, 47 µF can, ZD8, RTH1 footprint, bulk capacitor print, X2 capacitor |
| `feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg` | From CTRL-1 (rotated upright): U1, U2 over the slot, U5, SHR1, resistor designators |
| `U5_LM358P_marking.jpg` | From CTRL-3: TI logo and "LM358P" |
| `small-electrolytic-near-ZD1_47uF-105C_partial.jpg` | From PRI: the "47 µF -40+105 °C" can |
| `output-capacitors-tops-only_unreadable.jpg` | From OUT: the output cans (shows why they cannot be read) |
| `solder-side_reworked-joints-burnt-flux_spark-gap.jpg` | From `p1.jpg`: hand-reworked joints, DIP-8 pad row, sawtooth spark gap |

### A.1 Board, labels, mechanical

| Item | Marking read | Conf. | Photo / region | Side | Notes |
|---|---|---|---|---|---|
| PCB silkscreen | `PPQ-1003-R4`, `2001-11-02`, dot-matrix stamp `0309`, `HZ` in a circle, `94V0`, designer name on the edge | CLEAR | TOP centre; CTRL-1; CTRL-2 | - | INFERENCE: `0309` is a production date stamp (year 03, week 09, or the reverse); the board layout revision is from Nov 2001. This is older than the "2005" in the brief; the stamp is what the photo shows. |
| Unit label (wrapped round the bulk capacitor) | `MODEL:PPQ-1003D`; `INPUT: 100-240VAC 1.65A 50/60Hz`; `OUTPUT: V1 +3.3V 10A, V2 +5V 10A, V3 +12V 2.0..., V4 +24V 0.3...` | CLEAR (last digits of V3/V4 cut off) | BULK; PRI | - | Matches the datasheet ratings in report 01. |
| Fuse | Silkscreen `F 4A/250V`; cartridge fuse in clips | PARTIAL | TOP bottom-right | Primary | Body print not visible. |
| Warning text | "...PROTECTION AGAINST FIRE REPLACE ONLY WITH SAME TYPE AND RATING OF FUSE" | CLEAR | PRI; CTRL-1/2 | - | Runs along the board edge beside CN1, the optocouplers and U5. |
| CN1 | `CN1`, `AC/N`, `AC/L`; white header | CLEAR | TOP; PRI | Primary | AC input. |
| Output headers | Two white shrouded headers side by side, pins counted 8 + 5; designators not legible | PARTIAL | TOP top; OUT | Secondary | INFERENCE: CN3 (8-pin) and CN2 (5-pin) per the datasheet in report 01. |
| LED1 | `LED1`, green LED | CLEAR | TOP top-right | Secondary | Output-present indicator (INFERENCE). |
| Heatsinks | Two finned aluminium extrusions; primary one carries 2 screwed TO-220-size parts, secondary one at least 2 | PARTIAL | TOP; OUT; CTRL-2 | Both | Device markings face the heatsink or are in shadow: UNREADABLE. |

### A.2 Electrolytic capacitors

Diameters are estimates against the DIP-8 body (error at least 2 mm). "Position" uses the nearest legible silkscreen; where the capacitor's own designator is hidden this is stated.

| Designator / position | Marking read | Conf. | Photo / region | Side | Probably for (INFERENCE) |
|---|---|---|---|---|---|
| Bulk capacitor (`C5` is printed beside it; not certain it is this part's designator) | `Rubycon`, `CE 85°C`, `...V 100µF(M)`; white top disc printed `IMPACT`; voltage digits hidden under the model label | Brand, 100 µF, 85 °C CLEAR; voltage and series UNREADABLE | PRI centre; BULK; TOP | Primary | PFC bus storage. "CE" before the temperature is a type code printed on Japanese electrolytics, not a series name (INFERENCE; a forum thread on "CE" markings exists but was not read: https://www.badcaps.net/forum/general-topics/general-capacitor-questions-issues/90967-old-capacitor-series-with-ce-markings?p=1613804 , UNVERIFIED). Diameter about 22-25 mm. |
| `C9` (beside D1, R6, C1 and the X2 capacitor) | `-40+105°C` on the sleeve; value and voltage on the hidden side | PARTIAL (temperature only) | PRI left; CTRL-3 bottom | Primary | Small can (about 5 mm) a few cm from the controller: candidate for controller VCC or start-up decoupling. Must be read. |
| Can beside `ZD1` / `J22`, between FAN4803 and the primary heatsink (own designator hidden; `C14` printed nearby) | `47µF` (a decimal point or a leading digit could be hidden by the curvature, so 4.7 µF is not excluded), `-40+105°C`, vent mark; voltage not visible | PARTIAL | PRI right; CTRL-3 centre | Primary | The other candidate for the FAN4803 VCC reservoir (it sits next to ZD1, D13, R37 and SCR1). Read before ordering. |
| `C21` (beside `D7`) | Only rim fragments | UNREADABLE | OUT bottom-left; TOP | Primary | Small can (about 5 mm) next to the PFC inductor: gate-drive or auxiliary supply. |
| Blue/violet-sleeved can next to C21 / `D5` | Rim fragments "10" and "0" only | UNREADABLE | OUT bottom-left; TOP | Primary | About 8-10 mm. Sleeve colour differs from every other can on the board: either another brand/series from the factory or a replacement (INFERENCE; see A.6). |
| Small can at the primary corner below the blue one (silkscreen `C2?`) | none | UNREADABLE | TOP left of bulk capacitor | Primary | Auxiliary. |
| Small grey-topped can between bulk capacitor and PFC choke | none | UNREADABLE | TOP | Primary | Unknown. |
| Two small cans side by side near `C48`, beside `SHR1` and a zener | Rim fragments ("3", "0") | UNREADABLE | CTRL-1 right; TOP | Secondary | Sit in the reference / op-amp area: op-amp supply and loop compensation or soft-start (INFERENCE). |
| Five cans at the output edge (four in a row behind the headers, one between the two toroids) | Black sleeve, three-line "K" vent; rim fragments "40", "°C", "25", "2" | UNREADABLE (no complete value, voltage or brand) | OUT top; TOP top | Secondary | Output filters of the 3.3 V and 5 V rails (largest currents). About 10 mm each. |
| One can at the corner by `SVR1` | Black sleeve, K vent | UNREADABLE | CTRL-2 top-right; TOP | Secondary | Output filter of 12 V or 24 V (INFERENCE). About 10 mm. |
| One small can between the two blue film/ceramic parts near `LED1` | none | UNREADABLE | TOP top-right | Secondary | 24 V or post-filter (INFERENCE). |

Count: 15 electrolytics seen (7 primary including the bulk part, 8 secondary). More may hide under the heatsink overhangs.

### A.3 Integrated circuits, optocouplers, reference, SCR, transistors

| Designator | Type | Marking read | Conf. | Photo / region | Side | Probably for (INFERENCE) |
|---|---|---|---|---|---|---|
| 8-pin DIP by `C15`/`C16`/`C17`/`C18` (own designator hidden) | PFC + PWM controller | Fairchild "F" logo, `B26AD`, `FAN4803`, `CP2` | CLEAR | CTRL-3 centre; PRI; BULK | Primary | Controller. Soldered directly (no socket seen). |
| `U5` | Dual op-amp, DIP-8 | Texas Instruments logo, lot line partly legible (ends like `...A0BRG`), `LM358P` | Type CLEAR; lot line PARTIAL | CTRL-3 top-left (crop `a25_U5.jpg`); position in CTRL-1 | Secondary | Error amplifier for the mag-amp (3.3 V) loop and/or OVP comparator; it sits between SHR1 and the optocouplers. |
| `U1` | 4-pin optocoupler | Dark body, faint multi-line print, not legible at any enlargement | UNREADABLE (position CLEAR) | CTRL-1 top-left; CTRL-2 | Bridges primary/secondary | One of the two is main feedback, the other OVP (block diagram, report 01). Which is which cannot be told from photos. |
| `U2` | 4-pin optocoupler | Same body as U1; print not legible | UNREADABLE (position CLEAR) | CTRL-1; CTRL-2 | Bridges | As above. |
| `SHR1` | TO-92 | Silkscreen `SHR1` legible; rounded back faces the camera | UNREADABLE (position CLEAR) | CTRL-1 right; CTRL-2 | Secondary | Shunt reference (TL431 family expected, not confirmed). Next to `C41`, `R58`. |
| `SCR1` | TO-92-size part, flat face to camera | Two lines: `?T169D` (first character cut, looks like "B" or "3") and `W 31` | PARTIAL: consistent with **BT169D**; not certain | PRI centre (crop `7b8_SCR1.jpg`) | Primary | Latch for the over-voltage shutdown (OVP optocoupler fires the SCR, which holds the controller off until AC is removed). Sits beside FAN4803, `R27`, `R37`. |
| TO-92 near `R37` / `R43` / `R4x` (designator hidden) | Transistor or regulator | none visible (rounded back) | UNREADABLE | CTRL-2 bottom; CTRL-3; TOP | Primary | Start-up / VCC series element or opto buffer. The data sheet's block diagram mentions an "active start circuit" (report 01). |
| TO-92 near `D21` / `D22` / `R77` | Transistor or reference | none visible | UNREADABLE | OUT left; TOP top-left | Secondary | Mag-amp reset transistor (it sits by the trimmer near R78/R83 and the green toroid). |
| TO-220 standing alone near the blue-sleeved can / `D5` | Power device, metal tab | none visible | UNREADABLE | TOP left of bulk capacitor | Primary | Unknown (PFC diode or a regulator). |

### A.4 Diodes, zeners, thermistor, trimmers, passives, magnetics

| Designator | Type | Marking read | Conf. | Photo / region | Side | Probably for (INFERENCE) |
|---|---|---|---|---|---|---|
| `ZD1` | Glass zener, red-banded body | Body print not legible | Position CLEAR, value UNREADABLE | PRI right; CTRL-3 | Primary | VCC clamp for the FAN4803 (next to the 47 µF can and J22). |
| `ZD8` | Glass diode, dark red-brown body | none legible | Position CLEAR, value UNREADABLE | PRI left; TOP | Primary | Near CN1/C27/RTH1 and the controller: clamp on a sense or VCC node. |
| `ZD7`, `ZD10` | Glass zeners beside the corner trimmer | none legible | Designators PARTIAL (`ZD7` clear, `ZD10` read upside-down), values UNREADABLE | CTRL-2 top-right; TOP top-right | Secondary | OVP threshold zeners for the 5 V and/or 3.3 V rails. |
| Zener near `C48` / `R53` / `D18` | Glass zener | Silkscreen starts `ZD`, rest hidden | PARTIAL | CTRL-1 right | Secondary | Reference/OVP area. |
| `D1`, `D3`, `D4`, `D5`, `D7`, `D13`, `D18`, `D21`, `D22`, `D24` | Small axial diodes | Designators legible; body print not | Designators CLEAR | TOP; OUT; CTRL-1/2/3 | D1-D7, D13 primary; D18-D24 secondary | D1/D3 lie between the bulk capacitor and C9 (start-up / VCC rectifier path); D24 is beside L4. |
| `D12`, `D14` | Larger black axial diodes side by side | Print present, not legible | UNREADABLE | CTRL-3 (crop `a25_D12_D14.jpg`) | Primary | Rectifiers of the auxiliary (VCC) winding or snubber. |
| `RTH1` | Outline printed; a green dipped disc stands on the footprint; there is an open hole in the board inside the outline | Silkscreen CLEAR; body unmarked on the visible face | PARTIAL | PRI left; TOP bottom-right | Primary | NTC inrush limiter in series with the AC input. |
| `SVR1` | White single-turn trimmer, cross-slot | Silkscreen `SVR1` (read upside-down); value not visible | PARTIAL | CTRL-2 top-right; TOP | Secondary | The service manual figure (`m33-033.png`) labels SVR1 as the +5.3 V adjust and SVR2 as the +3.3 V adjust. |
| Second trimmer near `R78`, `R83`, `R82`, `C52` | Same type | Designator hidden | PARTIAL (position only) | OUT left; TOP top-left | Secondary | SVR2 (INFERENCE from the manual figure). |
| X capacitor (large cream box at the input) | Film | `MKP`, `X2`, `...00/56/B`, approval logos; value line cut off | PARTIAL | PRI left | Primary | EMI filter. `.../56/B` is the tail of a climatic-category code. |
| Green dipped film capacitor above FAN4803 | Film | `223J 100V` | CLEAR | BULK; PRI | Primary | 22 nF timing/filter at the controller. |
| Two cream box film capacitors (one at `C15`, one beside `C18`/ZD8) | Film | `.15J100` on one; the other faces away | CLEAR (one) | CTRL-3; PRI; TOP | Primary | 0.15 µF 100 V: controller decoupling (possibly VCC bypass) and compensation. |
| Green dipped film capacitors `C16`, `C17`, `C18`, `C33`, `C57`, `C52` | Film | No print visible | Designators CLEAR | CTRL-1; CTRL-3 | C16-C18 primary; C33, C52, C57 secondary | Compensation networks. |
| `C11`, other blue discs | Ceramic disc (safety/snubber) | none legible | Designator CLEAR | OUT; TOP | Primary / bridging | C11 with the large resistor `R10` beside the transformer: snubber. |
| Orange axial part beside `R37` | Axial ceramic capacitor or inductor | none | UNREADABLE | PRI bottom; CTRL-3 | Primary | - |
| Main transformer | Yellow-taped ferrite transformer | Label `CA3305?902` (one digit overwritten in pen; reads 5 or 6) | PARTIAL | OUT; TOP | Bridges | Main PWM transformer. |
| PFC inductor (EE core, yellow tape) | Inductor | Handwritten sticker `9400`; small printed label on the tape not legible | PARTIAL | TOP bottom-left | Primary | Boost inductor (with auxiliary winding per FAN4803 practice, report 02). |
| Input common-mode choke (sectioned bobbin, black frame) | Choke | `12280V` and a safety logo | CLEAR | TOP bottom-centre | Primary | EMI filter. |
| `L4` | Small toroid, dark cased core, about 10 turns of thick wire, white compound at its base | `L4` silkscreen | CLEAR (designator) | OUT left; TOP left of transformer | Secondary | **Mag-amp saturable reactor for the 3.3 V rail** (cased square-loop core with few turns, between the transformer secondary and the secondary heatsink, D24 beside it). INFERENCE, not a reading. |
| Green-cored toroid, few thick turns | Output choke | none | - | OUT; TOP top-left | Secondary | 3.3 V output inductor (near the second trimmer and the 8-pin header). |
| Red-wired toroid, several windings of different wire | Coupled output choke | none | - | TOP top-right; CTRL-2 | Secondary | Coupled inductor for 5 / 12 / 24 V. |
| Small air/rod coil between the output cans | Inductor | none | - | OUT | Secondary | Second-stage (pi) filter. |

### A.5 Layout facts that hint at the circuit (all INFERENCE from what is visible)

1. **Isolation boundary.** U1 and U2 sit side by side directly over a routed slot in the board (the table shows through it in CTRL-1 and CTRL-2); on the solder side two sawtooth spark gaps and wide bare-laminate strips mark the same boundary (`p1.jpg`). Everything on the U5/SHR1 side of the optocouplers is secondary; everything on the R19/R22 side is primary.
2. **Secondary control cluster.** SHR1, two small electrolytics, a zener, U5 (LM358P) and the optocoupler LEDs are within about 3 cm, between the two heatsinks. A TL431-type reference plus a dual op-amp is what a supply needs for a main loop (5 V) plus a second regulator (mag-amp for 3.3 V) plus OVP.
3. **Primary control cluster.** FAN4803, three green film capacitors, two 0.15 µF box films, a 22 nF film, C9, the "47 µF" can, ZD1, ZD8, SCR1 and a TO-92 are all in the corner beside CN1. SCR1 next to the controller fits an OVP latch that needs AC removal to reset, which is what the datasheet states (report 01).
4. **Start-up path.** Several series resistors (R5, R6 and neighbours) and diodes D1/D3 run from the bulk-capacitor area toward C9 and the controller. A TO-92 near R37/R43 could be the "active start" element. Not traceable from the photos.
5. **Mag-amp.** L4 (cased toroid) beside the transformer, a TO-92 and trimmer by the green toroid: consistent with a mag-amp post-regulator on 3.3 V with its own reset circuit.
6. **Minimum-load hint.** No large bleeder resistors are visible on the output side from above; the documented 2 A minimum on 5 V (report 01) is consistent with that.

### A.6 Signs of earlier repair, glue and discoloration

| Observation | Where | Conf. | Meaning (INFERENCE) |
|---|---|---|---|
| Repair-shop sticker "LIGA FONTE" with a numbered date grid and pen marks | SOLDER, centre | CLEAR | The unit has been through a repair shop at least once. |
| Handwritten label on the secondary heatsink: "CI 8 pinos DIP FAN4803" with one word struck out | TOP; OUT | CLEAR | Someone identified (and possibly replaced) the controller. |
| Hand-reworked joints with brown burnt-flux residue: a 2 x 4 pad group of a DIP-8; at least four large two-lead joints; a row along the output header edge; clusters near one board corner | `p1.jpg`, `p2.jpg`, `p3.jpg`, SOLDER | CLEAR (rework); which parts they belong to is not established | Factory wave joints on the same board are clean and bright, so these were re-soldered later. The DIP-8 group is probably the FAN4803 (matches the label). The two-lead joints may be capacitors or power devices that were changed or re-flowed; map them to the component side on the bench. |
| One electrolytic with a blue/violet sleeve among black-sleeved ones | TOP; OUT | CLEAR (colour), origin unknown | Possible non-original capacitor. |
| Pen scribble over the transformer label; handwritten "9400" sticker on the PFC inductor | OUT; TOP | CLEAR | Bench notes from an earlier repair. |
| Pink/red stain on the board edge between `C25`/`R37` and the warning text | PRI; CTRL-3; TOP | CLEAR (stain), cause unknown | Looks like ink or dye rather than charring; inspect. |
| Slight browning of the laminate around the large resistor `R10` / `C11` and under the primary-side power resistors | OUT | PARTIAL | Normal heat ageing of a hot resistor on this type of laminate; check the joints. |
| Glue | White/cream compound at the base of L4 and near C21; grey compound between the output cans | PARTIAL | No dark-brown, crusted glue is visible from these angles, but the bases of most cans cannot be seen. |
| Bulging or leakage | All visible can tops are flat; no electrolyte residue seen | PARTIAL (tops only) | Does not prove the capacitors are good; ESR loss shows no outward sign. |

---

## Part B - Datasheet facts for the identified parts

Only parts read with CLEAR or PARTIAL confidence are covered as "ours". Optocouplers and the reference are covered as candidate families because the brief asks for the comparison; **their type on our board is still unknown**.

### B.1 Bulk capacitor: Rubycon, 100 µF, 85 °C (series and voltage unread)

| Fact | Label | Source |
|---|---|---|
| Rubycon's current 85 °C snap-in family USC is rated 3000 h load life, 10-450 V, with -40/-25 to +85 °C ranges. | VERIFIED | https://www.mouser.com/new/rubycon/rubycon-usc-snap-in-electrolytic-capacitors/ |
| A current Rubycon 100 µF 400 V 85 °C part (400USG100MEFCSN22X25) is a 22 x 25 mm snap-in rated 3000 h at 85 °C. | VERIFIED (size inferred by the page from the part number) | https://www.digikey.com/en/products/detail/rubycon/400USG100MEFCSN22X25/3564963 |
| The 22-25 mm diameter estimated from the photo matches that class of part; the original's series, voltage (400 or 450 V) and mounting (snap-in or leaded) are not known. | INFERENCE | photos PRI, BULK |
| 105 °C replacements with stock in Brazil are already listed in report 05 (Rubycon TXW/QXW, Nichicon UTF, Chemi-Con KXJ, KEMET ESU). | VERIFIED there | report 05 |
| Meaning of the white "IMPACT" top disc: nothing found. | UNVERIFIED | search returned only distributor listings |

Ageing note (INFERENCE): an 85 °C general-purpose part from 2003 next to a PFC inductor is past any rated life figure, but bulk capacitors usually lose capacitance slowly; a weak bulk part shows as shorter hold-up and more 100/120 Hz ripple, not as a failure to start. Test: capacitance at 100/120 Hz and ESR; on the scope, bus ripple (primary-side measurement, isolation transformer required).

### B.2 Small 105 °C electrolytics (C9, the "47 µF" can, output cans): candidate modern series

Their original brand/series is unread, so no original datasheet can be cited. Facts on the usual replacement series:

| Series | Facts | Label | Source |
|---|---|---|---|
| Rubycon **ZLH** | Described as miniaturized, long life, low impedance; -40 to +105 °C; 6.3-100 V; 6,000-10,000 h at 105 °C. Examples (100 kHz): 100 µF 50 V 8x11.5 mm 0.074 ohm / 724 mA; 470 µF 16 V 8x11.5 0.056 ohm / 945 mA; 1000 µF 16 V 10x16 0.028 ohm / 1760 mA; 1000 µF 10 V 10x12.5 0.039 ohm / 1330 mA; 2200 µF 10 V 10x23 0.018 ohm / 2250 mA; 470 µF 35 V 10x16 0.028 ohm / 1760 mA. No 47 µF 50 V in the table read. | VERIFIED | https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/ZLH-Aluminium-Capacitor_Rubycon.pdf |
| Rubycon **YXF** | Long-life low-impedance miniature type; -40 to +105 °C; 6.3-250 V; load life 2,000-10,000 h. 1000 µF 10 V 10x12.5: 0.16 ohm / 580 mA. | VERIFIED (other rows were garbled in extraction and are not quoted) | https://www.electrokit.com/upload/product/40522/40522001/e_YXF.pdf |
| Nichicon **UPW** | Low-impedance type for switching supplies; -55 to +105 °C; 6.3-100 V; 15-15,000 µF; 2,000-8,000 h. | VERIFIED | https://www.nichicon.com/en-us/products/aluminum-electrolytic-capacitors/miniature-aluminum-electrolytic-capacitors/high-reliability-type/upw/ |
| Panasonic **FR** | Radial series rated up to 10,000 h at 105 °C. | VERIFIED (summary page only; ESR tables not read) | https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-lead-type/series/83367 |
| Chemi-Con **KYB** (successor of KYA in the KY family) | Low-impedance 105 °C; -40 to +105 °C; 6.3-100 V; 8,000 h (6.3-10 V) and 10,000 h (16-100 V). | VERIFIED | https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/KYBLL-e.PDF |

Reading across the two Rubycon tables (INFERENCE): for the same 1000 µF 10 V 10x12.5 mm can, ZLH has about one quarter of the YXF impedance and more than twice the ripple rating. A 2001 design most likely used a YXF-class or older part, so ZLH/KYB/FR are a step lower in ESR, within the "up to a factor of a few" band recommended in report 05, and far from polymer values.

For the small primary cans (C9 and the 47 µF one), any of these series in 50 V is suitable once the true value is read; keep the capacitance the same because the FAN4803 start-up and hiccup timing depend on it (report 02).

### B.3 SCR1 = BT169D (PARTIAL reading)

| Fact | Label | Source |
|---|---|---|
| BT169D: 400 V off-state, 0.8 A RMS / 0.5 A average, sensitive gate with 200 µA maximum trigger current, 0.8 V maximum gate trigger voltage, 5 mA maximum holding current, TO-92; listed as active (WeEn). | VERIFIED | https://www.digikey.co.uk/en/products/detail/ween-semiconductors/BT169D-112/1155208 |
| Because the gate needs only microamps, a leaky driving transistor/optocoupler, noise on the gate, or a missing gate-cathode resistor can fire it; once latched it stays on while more than the holding current flows. | INFERENCE | from the figures above |
| Bench test out of circuit: 9-12 V through about 1 k ohm (anode current above 5 mA); it must block until the gate is touched to the anode through about 47 k ohm and then stay on until the supply is interrupted. In circuit: with AC off and the bulk capacitor discharged, check that anode-cathode is not shorted. | INFERENCE | - |
| Relevance to the fault: a marginally triggering SCR would give "dead until AC is cycled", not "starts after re-plugging the DC side". | INFERENCE | report 07 context |

The exact pin order must be taken from the manufacturer PDF before replacing; it was not shown on the page read.

### B.4 U5 = LM358P (CLEAR)

| Fact | Label | Source |
|---|---|---|
| Top marking of the PDIP part is "LM358P". | VERIFIED | https://www.ti.com/lit/gpn/lm358b |
| Supply 3-30 V; input range includes the negative rail and stops about 1.5 V below V+ (2 V over temperature); offset 3 mV typ / 7 mV max; 0-70 °C; pins: 1 OUT1, 2 IN1-, 3 IN1+, 4 V-, 5 IN2+, 6 IN2-, 7 OUT2, 8 V+. | VERIFIED | same |
| The improved LM358B (3 mV max offset, 36 V, -40 to 85 °C, 2 kV ESD) is not offered in PDIP in that datasheet; the pinout is the same. | VERIFIED | same |
| The forum sibling unit carried an HA17358A (a 358-type from another maker), so any genuine DIP-8 LM358/LM258 is a functional replacement. | INFERENCE (sibling report is in report 06) | - |
| Bipolar op-amps like this do not wear out; replace only if a measurement shows a fault (e.g. output stuck, inputs not tracking in the linear region). Fit a socket only if the board is already being reworked. | INFERENCE | - |

### B.5 Optocouplers U1/U2 (type on our board UNREAD): what must match

| Parameter | Sharp PC123 | Sharp PC817X | Everlight EL817 | Lite-On LTV-817 |
|---|---|---|---|---|
| Isolation voltage | 5 kV rms, 1 min | 5.0 kV rms, 1 min | 5000 V rms, 1 min | 5000 V rms, 1 min |
| Insulation statement | Called a reinforced-insulation type; internal isolation distance min 0.4 mm; 8 mm creepage only on the wide lead-form versions | UL1577 "double protection"; creepage not given in the sheet read | Creepage not stated in the sheet read | Creepage not stated in the sheet read |
| VDE | Optional (DIN EN 60747-5-5) | Not mentioned in the sheet read | VDE approval listed under features | Optional; ordered with "-V"; package note says "V" is printed for the VDE option |
| CTR (IF 5 mA, VCE 5 V) | 50-400 % | 50-600 % | 50-600 % | 50-600 % |
| Rank marks | none 2.5-20 mA; L 2.5-7.5; M 5-12.5; N 10-20; E 5-10 mA (collector current at 5 mA, i.e. L 50-150 %, M 100-250 %, N 200-400 %, E 100-200 %) | A 4-8 mA; B 6.5-13; C 10-20; D 15-30 mA (A 80-160 %, B 130-260 %, C 200-400 %, D 300-600 %) plus combined ranks | L 50-100 %; A 80-160; B 130-260; C 200-400; D 300-600 | L 50-100 %; A 80-160; B 130-260; C 200-400; D 300-600 |
| Rank on the body | Printed rank mark | Printed rank mark next to anode mark, factory mark and date code | Rank mark "may or may not be marked"; factory letter T/C; year and week | Optional rank mark; factory letter W/Y; 2-digit year and week |
| VCEO | 80 V | 80 V (35 V for date codes May 1997 to July 2002) | 35 V | 35 V |
| Pins | 1 anode, 2 cathode, 3 emitter, 4 collector | same | (not in the text read) | (not in the text read) |
| Source (all VERIFIED on the fetched sheet) | https://www.mouser.com/datasheet/2/365/PC123XxYSZ1B_e-1360258.pdf | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf | https://www.mouser.com/datasheet/2/143/EL817M_EL817S-1165962.pdf | https://www.mouser.com/catalog/specsheets/Lite-On_LTV-8x7%20series.pdf |

Percent values in brackets for the Sharp parts are my conversion of the collector-current limits at 5 mA (INFERENCE by arithmetic).

Consequences for the replacement (INFERENCE unless a source is cited):
- All four families share the 4-pin DIP footprint and 5 kV rating, so they are mechanically interchangeable, but the **rank letters do not mean the same thing across families** (a Sharp PC123 "M" is 100-250 %, close to an 817 "B", not to an 817 "A"). Read the original's type and rank letter, then pick the overlapping range.
- The main-loop optocoupler's CTR is part of the loop gain. A much higher rank raises gain and can cause instability; a much lower one can leave the controller unable to pull down at light load. For the OVP optocoupler the rank matters less.
- If the originals are a reinforced-insulation or wide-lead (8 mm creepage) type, the replacement must be the same class and lead form. Our optocouplers appear to straddle a slot, which suggests the design relied on creepage; measure the row spacing (7.62 or 10.16 mm) before ordering.
- For a safety-relevant part, buy from an authorised distributor and prefer a VDE-marked version; the optocoupler is the only component here that stands between mains and the scanner logic.
- 35 V VCEO parts (EL817, LTV-817) are adequate only if the transistor side never sees more than that; on a FAN4803 the feedback pin circuitry runs from VCC (clamped below about 18 V, report 02), so this is expected to be fine, but confirm where the collector connects.

Ageing: Würth's application note attributes CTR loss to the LED and models it as accelerated by forward current and temperature; under its model (80 °C, 5 mA, continuous) the average loss is at most 5 % and the 2-sigma bound keeps at least 87 % of initial CTR over 25 years. VERIFIED, https://www.we-online.com/components/media/o303314v410%20ANO006b%20EN.pdf . INFERENCE: for a quality part at a few mA, 20 years of service does not by itself explain a start-up fault; replacing both is cheap insurance, not a likely cure (same conclusion as report 06). Bench test: 5 mA through the LED (e.g. 5 V and 820 ohm), 5 V on the collector through 100 ohm to a meter; collector current divided by 5 mA is the CTR; compare the old and new parts.

### B.6 Reference SHR1 (type UNREAD): TL431 versus TLV431

| Fact | TL431 | TLV431 | Label / source |
|---|---|---|---|
| Reference voltage | 2.495 V typ; grades 2 % (2.440-2.550 V), A 1 %, B 0.5 % | 1.24 V typ; 1.5 %, A 1 %, B 0.5 % | VERIFIED: https://www.ti.com/lit/gpn/tl431 and https://www.ti.com/lit/gpn/tlv431 |
| Cathode voltage | 36 V recommended max | 6 V recommended max (7 V absolute) | VERIFIED, same |
| Minimum cathode current to regulate | 0.4 mA typ, 1 mA max (standard grade) | 55 µA typ, 80-100 µA max | VERIFIED, same |
| Cathode current | 1-100 mA | 0.1-15 mA | VERIFIED, same |
| TI TO-92 top marking | `TL431C`, `TL431AC`, `TL431I`, `TL431AI`, `T431B`, `Z431B` | `V431AC`, `TV431B` | VERIFIED, same (package addenda) |
| TO-92 pin order | not clearly extracted from the TL431 sheet | 1 cathode, 2 anode, 3 REF | VERIFIED for TLV431 only |
| TL432 | Same electrical part with cathode and REF swapped on the small SMD packages | - | VERIFIED, TL431 sheet |

How to tell on our board (INFERENCE): read the flat face (other makers print e.g. "431", "KA431", "AZ431" plus a grade letter); and measure REF-to-anode with the supply running: about 2.5 V means a TL431 class part, about 1.24 V a TLV431 class. A 5 V rail regulated through a divider works with either, but the divider was calculated for one of them, so fitting the other moves the output voltage by a factor of two in the reference term. A TLV431 must never be fitted where the cathode can exceed 6 V (for instance if the optocoupler LED is fed from the 12 V rail). Replace with the same reference voltage and the same or better tolerance grade.

### B.7 Zeners (values UNREAD) and RTH1

- Small glass zeners of this style are 500 mW DO-35 parts whose type is printed on the glass in tiny characters or coded; typical family data: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/3530/BZX55C-Rev.08.pdf (UNVERIFIED: located, not read).
- Test (INFERENCE): lift one lead and feed 1-5 mA from a bench supply through a series resistor (e.g. 30 V and 10 k ohm); the voltage across the diode is its zener voltage. Compare with the function: a VCC clamp for a FAN4803 is expected in the mid-to-high teens of volts (report 02); OVP zeners are expected a little above 3.3 V and 5 V. A leaky VCC zener (soft knee near the 12 V start threshold) is a recognised cause of failure to start, so ZD1 and ZD8 deserve a leakage check at about 11 V.
- NTC inrush limiter: TDK names cracking (mechanical stress on the joints or body) as the most common thermistor failure and describes thermal runaway when the current rating is exceeded. VERIFIED, https://product.tdk.com/en/techlibrary/applicationnote/failure-modes-countermeasures-of-ntc.html . That page is about NTCs in general, not inrush service. Test (INFERENCE): cold resistance should be a few ohms to a few tens of ohms and fall when warmed; look for hairline cracks and re-flow the joints. An NTC cannot cause the symptom "starts after re-plugging the DC side".

### B.8 X2 and film capacitors

- The three-number code on film capacitors is the climatic category: lowest temperature (40 means -40 °C), highest temperature, and the number of days of damp-heat test at 95 % RH and +40 °C (IEC 60068-1). VERIFIED, https://forum.digikey.com/t/climatic-category-on-film-capacitors/2952 . Our part shows `...00/56/B`, consistent with 40/100/56 (INFERENCE for the hidden first digits).
- INFERENCE: X2 capacitors across the mains lose capacitance with age; that affects conducted EMI only, not start-up. Measure it while the board is out; replace with the same value and X2 class if it has lost more than about 20 %.

### B.9 Which capacitor brands Mean Well used, and failure history

| Claim | Label | Source |
|---|---|---|
| Our unit (stamp 0309): the bulk capacitor is Rubycon. No other capacitor brand is readable. | VERIFIED in photo | PRI, BULK |
| A Mean Well MWP-606 recapped by a forum member contained CapXon GL/GS/KM, Jamicon TK, Samxon LP/KM and one Rubycon YXG; no capacitor in it was confirmed failed; the unit's year is not given. | REPORTED (read on page) | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/68243-recapping-mean-well-mwp-606?p=1317565 |
| A lot of intermittent Mean Well units (model not given) had small-value capacitors, branded as written by the poster "Capcon and Elite", with ESR two to ten times that of new parts (0.47 µF, 10 µF, 47 µF at 50 V); a partial recap restored them. | REPORTED (read on page) | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf |
| An official Mean Well statement naming its capacitor suppliers was not found; the Mean Well lifetime article returned "page not found". | UNVERIFIED | https://www.meanwell.com/newsInfo.aspx?c=5&i=739 |
| Capacitor plague: higher-than-expected failures of non-solid aluminium electrolytics from 1999 to 2007; most affected parts were made 1999-2003 and failed 2002-2005; mainly low-ESR / low-impedance / high-ripple series, especially from some Taiwanese makers; brands named in the article are Tayeh, Choyo and Chhsi. | VERIFIED | https://www.wikiwand.com/en/articles/Capacitor_Plague |
| Cause given: a water-based electrolyte copied without its stabilising additives, which corrodes the foil and generates hydrogen; symptoms are bulging or vented cans. Rubycon appears in the article as the owner of the original formula, not as an affected maker. | VERIFIED | https://en.wikipedia.org/wiki/Capacitor_plague |
| A widely copied "bad list" includes CapXon, Su'scon, Teapo, Lelon, Fuhjyyu, Tayeh, OST and others; several participants dispute it and blame heat and design for some entries; Rubycon, Panasonic, Nichicon and Chemi-Con are named as reputable. | REPORTED (read on page) | https://www.eevblog.com/forum/chat/bad-cap-manufacturers/msg373175 |
| A PSU reference ranks Japanese makers (Rubycon, Chemi-Con, Nichicon, Panasonic and others) first; Teapo, SamXon, Elite and others second tier; Jamicon and CapXon third; Su'scon, Lelon, Ltec, Fuhjyyu and others fourth; and stresses that the series matters as much as the brand. | VERIFIED | https://www.tomshardware.com/reviews/power-supplies-101,4193-5.html |
| No source was found documenting plague-type failures specifically in Mean Well supplies of 2004-2006. | UNVERIFIED (negative result) | - |

What this means for our unit (INFERENCE): the output cans and small primary cans must be read for brand. If they turn out to be CapXon, Jamicon, Samxon or Elite, the forum evidence above (small 50 V parts drifting high in ESR) supports replacing every small electrolytic, with the two near the FAN4803 first. If they are Rubycon like the bulk part, age alone (over 20 years) still justifies the planned recap, but the expectation of finding a clearly bad part is lower.

---

## Photos still needed

Take them with the board out of the scanner, AC unplugged and the bulk capacitor discharged and measured (below 5 V). Use daylight or a diffuse lamp from the side, no flash; phone 20-30 cm away and zoom 2x instead of moving closer; one subject per photo; tap to focus on the print; take two shots of each.

1. **U1 and U2 tops**, straight down, light raking from one side (the print is laser-etched and only shows at a shallow light angle). Needed: maker logo, type, rank letter, "V" mark, date code. Also one side view showing the lead form, and measure the row spacing with a ruler in the frame.
2. **SHR1 flat face**: shoot horizontally from the transformer side (the flat faces away from the board edge in the present photos). Same for the **TO-92 near R37/R43** and the **TO-92 near D21/D22**.
3. **SCR1 flat face**, square-on and in focus, to confirm "BT169D" and the second line.
4. **Every electrolytic from the side, all the way round** (two or three shots each so the full sleeve text is covered): C9; the can by ZD1/J22; C21; the blue-sleeved can; the small cans by the bulk capacitor; the two by SHR1/C48; the five output cans; the can by SVR1; the small can by LED1. Needed for each: brand, series letters, µF, V, temperature, and the silkscreen designator at its foot. A dental mirror or shots after removing the heatsink screws may be needed for the output row.
5. **Bulk capacitor**: lift the edge of the model label (or photograph from the PFC-inductor side) to read the voltage and the series letters next to "Rubycon"; one shot of its base to see whether it is snap-in or leaded, with a ruler across the diameter.
6. **All zeners** (ZD1, ZD7, ZD8, ZD10 and the one near C48), macro, rotated so the printed side faces up; list which silkscreen each belongs to. If the print is unreadable, measure them as in B.7.
7. **RTH1 body** from both faces, and the fuse body print.
8. **Semiconductors on both heatsinks**: shoot along the heatsink from each end at board level; if the print is still hidden, note it after unscrewing during the recap. Include the lone TO-220 near D5.
9. **Trimmers**: top and side of both, to read the value code and confirm which one is SVR1/SVR2.
10. **Output header silkscreen** (CN2/CN3 and pin 1 marks) and any rail labels printed near the headers.
11. **Solder side, four overlapping quadrant shots, square-on and sharp**, plus one of the whole board with the same orientation as a top photo (mirror it later). These let the reworked joints be matched to components and the primary start-up path be traced.
12. **Board-level side views** (camera at board height from each of the four sides) to check for dark glue under components and for bulged capacitor bases.
13. Close-up of the **pink stain** at the edge near C25/R37 and of the laminate around **R10**.
